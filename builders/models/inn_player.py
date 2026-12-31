"""The player: a little painted wooden person who runs the inn, and is dressed from a wardrobe.

Lengths are in metres, standing at the origin and facing +Z. The hands float. There are no arms.

Each part of the body has a material of its own, painted in neutral shades. Setting the one
colour of a material repaints that part.

The game camera looks down 57 degrees, so the face is painted a little high on the head, and
a player at work looks up by TIP.
"""

from typing import NamedTuple

from handpaint import FINISHES, Piece, V, cos, ease, noise, np, pi, rgb, rot, shade, sin, tau, unit
from inn_shapes import Patron, power
from revolving import join, split

PARTS = ("face", "hair", "body", "cuffs", "shoes", "eyes")
FINISHES.update({k: (0.0, 0.9, {}) for k in PARTS})
EYES = "231b19"
LOOKS = {
    "birch": dict(face="f6c795", hair="d97830", body="8e8840", cuffs="dda24e", shoes="7c5545"),
    "oak": dict(face="e3ac6c", hair="4d4034", body="6a84a0", cuffs="c2453c", shoes="cb9233"),
    "maple": dict(face="c48a5c", hair="9c5c3a", body="e8cc9e", cuffs="8aa06e", shoes="82606a"),
    "walnut": dict(face="a86f48", hair="c9b69c", body="d96c34", cuffs="6e8ac4", shoes="9aaa7e"),
}
SIDES = {1: "L", -1: "R"}
# At work the neck tips the head back by NOD degrees, and the face turns up by TIP in all, about the middle of the head.
NOD, TIP = 10.0, 22.0
# Where the middle of a carried plate's underside goes, clear of the chin and in front of the chest.
CARRY = V(0, 0.78, 0.527)
# From the middle of the left mitten to the edge of the plate it holds.
PALM = 0.0455 * V(-0.8314, -0.2536, -0.4945)


class Build(NamedTuple):
    """Overall height, head width, body width, the size of hands and feet beside the drawing, and how far out the hands hang."""

    height: float
    head: float
    wide: float
    scale: float
    reach: float

    @property
    def r(self):
        return self.head / 2

    @property
    def middle(self):
        """The middle of the head."""
        return V(0, self.height - self.r, 0)

    @property
    def base(self):
        """The bottom of the body."""
        return 0.120 * self.scale

    @property
    def neck(self):
        """Where the body meets the head."""
        return self.middle[1] - (self.r**2 - (self.wide / 2 * np.interp(1, PEAR[:, 1], PEAR[:, 0])) ** 2) ** 0.5

    def waist(self, t):
        """A height on the body, from its bottom at 0 to the head at 1."""
        return self.base + (self.neck - self.base) * t

    def girth(self, y):
        """Half the width of the body at a height."""
        return self.wide / 2 * np.interp((y - self.base) / (self.neck - self.base), PEAR[:, 1], PEAR[:, 0])

    def hand(self, s):
        return V(s * self.reach, self.waist(0.69), 0.02 * self.scale)

    def shoulder(self, s):
        """Where an arm would start. There is none, but a cuff that points here makes its hand belong to the body."""
        return V(s * 0.8 * self.girth(self.waist(0.86)), self.waist(0.86), 0)

    def foot(self, s):
        return V(s * 0.130 * self.scale, 0.075 * self.scale, 0)

    @property
    def nodes(self):
        """The places that accessories sit on: three under the body, and three under the head."""
        back = self.waist(0.62)
        eyes = self.middle + self.r * toward(0.0, EYES_AT)
        return dict(neck=V(0, self.neck, 0), outfit=V(0, self.base, 0), back=V(0, back, -self.girth(back)), hat=V(0, self.height, 0), hair=self.middle, **{"face-wear": eyes})


def figure(height, heads=2.05):
    """The proportions of the drawing at any height."""
    head = height / heads
    return Build(height, head, 0.74 * head, height / 1.34, 0.525 * head)


BUILD = figure(1.22)
# The body from its bottom to the head: its width beside its widest, and the height from 0 to 1. The curve is the drawing's, a little lower.
PEAR = np.array([(0, 0), (0.300, 0.004), (0.530, 0.020), (0.700, 0.051), (0.820, 0.095), (0.905, 0.148), (0.962, 0.208), (0.992, 0.274), (1.0, 0.340), (0.992, 0.410), (0.965, 0.490), (0.917, 0.580), (0.848, 0.680), (0.760, 0.785), (0.655, 0.888), (0.540, 0.988), (0.465, 1.060)])


def paint(seed=0, deep=0.10, comb=None, pale=None):
    """Almost white, to be multiplied by any colour: faint broad patches, fine dry strokes and a soft darker underside.

    comb gives the points that the strokes are drawn in, 1 metre across them for every 10 along. pale adds a little light, as at an edge.
    """

    def coat(s):
        q = s.w * (1, 0.1, 1) if comb is None else comb(s.w)
        k = 0.028 * noise(s.w, (5, 9, 5), seed, 2) + 0.020 * noise(q, 62, seed + 40, 2) + 0.022 * ease(0.1, 1.0, s.n[:, 1]) - deep * ease(-0.1, -1.0, s.n[:, 1])
        return shade(s.fill("f4f4f4"), np.minimum(k + (pale(s.w) if pale else 0), 0.045))

    return coat


# The head

# The hairline on the ball, in degrees up from level, and half the width of the face. The face runs on down under the chin, so no hair shows there.
HAIRLINE, CHIN, WIDE, SOFT = 34.0, -82.0, 70.0, 0.62
EYES_AT = -7.5


def toward(across, up):
    """A direction from the middle of the head, in degrees across from the front and up from level."""
    a, e = np.radians(across), np.radians(up)
    return np.stack((np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)), -1)


def outline(n):
    """The edge of the face as evenly spaced directions, a wide shape with soft corners."""
    t = np.linspace(0, tau, 1441)
    mid, tall = (HAIRLINE + CHIN) / 2, (HAIRLINE - CHIN) / 2
    p = toward(WIDE * power(np.cos(t), SOFT), mid + tall * power(np.sin(t), SOFT))
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.stack([np.interp(np.linspace(0, far[-1], n + 1), far, p[:, k]) for k in range(3)], -1)
    return q / np.linalg.norm(q, axis=1)[:, None]


def between(a, b, k):
    """Part of the way round the ball from a to b."""
    w = np.arccos(np.clip((a * b).sum(-1, keepdims=True), -1, 1))
    return (np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w)


def head(m, b, n=52):
    """One true ball. The face and the hair meet along an edge of the mesh, so their join is crisp and flush."""
    edge, mid = outline(n), toward(0.0, (HAIRLINE + CHIN) / 2)[None]
    ball = lambda d: b.middle + b.r * d  # noqa: E731

    def combed(p):
        """Strokes run from the brow over the crown and down the back, so nothing meets in a point on top."""
        q = p - b.middle
        return np.column_stack((q[:, 0], 0.1 * b.r * np.arctan2(q[:, 1], q[:, 2]), 0 * q[:, 0]))

    def hairline(p):
        """The painted edge of the hair, a little paler."""
        far = np.linalg.norm((p - b.middle)[:, None] / b.r - outline(156)[None], axis=2).min(1) * b.r
        return 0.05 * np.exp(-((far / 0.008) ** 2))

    closing(m, [ball(between(np.repeat(mid, n + 1, 0), edge, k)) for k in np.linspace(1, 0, 7)], 3, paint(1, comb=combed), mat="face", crease=180)
    closing(m, [ball(between(edge, np.repeat(-mid, n + 1, 0), k)) for k in np.linspace(0, 1, 16)], 10, paint(2, comb=combed, pale=hairline), mat="hair", crease=180, flip=True)


def closing(m, rows, at, coat, **kw):
    """Rows of points that close at a pole. From one row on, where they crowd together, every other column is left out."""
    rows = np.array(rows)
    few = rows[at:, ::2].copy()
    rows[at, 1::2] = rows[at, 2::2]
    m.grid(rows[: at + 1], coat, **kw)
    m.grid(few, coat, **kw)


def eyes(m, b, across=24.0):
    """Two plain dark ovals, low on the ball and wide apart."""
    w, h, a = 0.102 * b.r, 0.155 * b.r, np.linspace(0, tau, 21)
    for s in (1, -1):
        e = toward(s * across, EYES_AT)
        right = unit(np.cross((0, 1, 0), e))
        high = np.cross(e, right)
        rows = []
        for k, lift in ((1.0, -0.0012), (0.90, 0.0030), (0.0, 0.0046)):
            d = e * b.r + np.outer(w * k * np.cos(a), right) + np.outer(h * k * np.sin(a), high)
            rows.append(b.middle + d / np.linalg.norm(d, axis=1)[:, None] * (b.r + lift))
        m.grid(np.array(rows), "ffffff", mat="eyes", density=0.2)


# The hands and feet

# How far the fingers swing out from straight down, so that the cuff points at a shoulder, and the bare hand's half sizes.
SPLAY = 40.0
HAND = V(0.0915, 0.0955, 0.0935)
# One short fat thumb on the inner side, from its root under the cuff to its tip.
THUMB, PLUMP = (V(-0.0500, 0.0380, 0.0230), V(-0.0790, 0.0080, 0.0350)), 0.0315


def lobes(p, s):
    """How far points are from a bare ball of a hand and from its thumb, and how far along the thumb they are."""
    a, b = (q * (s, 1, 1) for q in THUMB)
    k = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return (np.linalg.norm(p / HAND, axis=-1) - 1) * HAND.min(), np.linalg.norm(p - a - k[..., None] * (b - a), axis=-1) - PLUMP, k


def skin_of(p, s):
    """How far points are from the surface of the hand and thumb, which melt together more at the thumb's root than at its tip."""
    ball, thumb, k = lobes(p, s)
    soft = 0.030 - 0.023 * ease(0.1, 0.95, k)
    h = np.clip(0.5 + 0.5 * (thumb - ball) / soft, 0, 1)
    return thumb + (ball - thumb) * h - soft * h * (1 - h)


def palm(at, R, k, s):
    """Plain paint with a soft shadow where the tip of the thumb leaves the hand."""
    base = paint(3)

    def coat(q):
        ball, thumb, far = lobes((q.w - at) @ R / k, s)
        return shade(base(q), -0.13 * np.exp(-(((thumb - ball) / 0.0060) ** 2)) * ease(0.30, 1.0, far))

    return coat


def mitten(m, b, s, n=22):
    """A smooth plump mitten with one small thumb, closed by a thick soft cuff. Its fingers point down and out."""
    y = unit(THUMB[1] * (s, 1, 1))
    x = unit(np.cross(V(0, 1, 0), y))
    A = np.column_stack((x, y, np.cross(x, y)))
    # Rings run from the far side of the hand to the tip of the thumb, closer together at its edge.
    up, round_ = np.radians([180, 164, 147, 130, 114, 98, 83, 68, 54, 41, 31, 24, 20, 16.5, 12, 6, 0]), np.linspace(0, tau, n + 1)
    d = np.stack((np.outer(np.sin(up), np.sin(round_)), np.outer(np.cos(up), np.ones(n + 1)), np.outer(np.sin(up), np.cos(round_))), -1) @ A.T
    t = np.full(d.shape[:2], 0.16)
    for _ in range(90):
        t = t - 0.7 * skin_of(d * t[..., None], s)
    p = d * t[..., None]
    p[:, -1] = p[:, 0]
    R = rot(s * SPLAY, V(0, 0, 1))
    rolled = lambda w: 0.04 * np.exp(-(((np.linalg.norm(((w - b.hand(s)) @ R / b.scale)[:, ::2], axis=1) - 0.074) / 0.009) ** 2))  # noqa: E731
    with m.at(b.hand(s), R, b.scale):
        m.grid(p, palm(b.hand(s), R, b.scale, s), mat="face", crease=180)
        m.lathe([(0.058, 0.044), (0.0702, 0.0622), (0.0750, 0.0725), (0.0725, 0.0895), (0.0605, 0.1055), (0.036, 0.1155), (0, 0.119)], n, paint(4, pale=rolled), mat="cuffs", crease=180)


def foot(m, b, s):
    """A stubby round shoe, a little wider at the toe than at the heel."""
    k = b.scale
    rows = [(0.0, 0.0), (0.79, 0.0), (0.925, 0.010), (0.985, 0.030), (1.0, 0.056), (0.975, 0.084), (0.900, 0.111), (0.775, 0.134), (0.600, 0.149), (0.360, 0.1565), (0.0, 0.158)]
    welt = lambda w: 0.03 * np.exp(-(((w[:, 1] / k - 0.052) / 0.020) ** 2)) - 0.10 * ease(0.014, 0.0, w[:, 1] / k)  # noqa: E731
    with m.at((b.foot(s)[0], 0, 0.030 * k), rot(s * 10, V(0, 1, 0)), k):
        m.lathe(rows, 24, paint(5, pale=welt), mat="shoes", crease=70, shape=lambda a, r, y: (0.110 * r * np.sin(a) * (1 + 0.07 * np.cos(a)), y, 0.134 * r * np.cos(a)))


# The whole figure


class Player(Patron):
    """A figure whose materials each take one colour."""

    def __init__(self, sheet=(1024, 1024), **kw):
        super().__init__(sheet, **kw)
        self.steady, self.moods = False, {"rest": {}}

    # Use the same adaptive PNG/JPEG finish on the wooden player and all its clothes.
    image_bytes = Piece.image_bytes

    def _shadow(self, scene, p, n, samples=28):
        # The same grey for red, green and blue.
        return np.repeat(super()._shadow(scene, p, n, samples).mean(1, keepdims=True), 3, 1)

    def glb(self, name, mood="rest", look=None):
        return tinted(super().glb(name, mood), {**LOOKS["birch"], "eyes": EYES, **(LOOKS.get(look, {}) if isinstance(look, str) else look or {})})


def linear(tone):
    c = rgb(tone) / 255
    return [round(float(v), 4) for v in np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)]


def tinted(data, tones):
    """Name each material after its part and give it its colour."""
    g, body = split(data)
    for m in g["materials"]:
        m["name"] = m["name"].lower()
        if m["name"] in tones:
            m["pbrMetallicRoughness"]["baseColorFactor"] = [*linear(tones[m["name"]]), 1]
    return join(g, body)


def player(build=BUILD):
    b, m = build, Player()
    m.build = b
    with m.joint("Body", (0, b.base, 0)):
        m.lathe([(r * b.wide / 2, b.waist(t)) for r, t in PEAR], 30, paint(6), mat="body", crease=180)
        for name in ("neck", "outfit", "back"):
            m.socket(name, b.nodes[name])
        with m.joint("Head", (0, b.neck, 0)):
            head(m, b)
            with m.joint("Eyes", b.middle + b.r * toward(0.0, EYES_AT)):
                eyes(m, b)
            for name in ("hat", "hair", "face-wear"):
                m.socket(name, b.nodes[name])
    for s in (1, -1):
        with m.joint(f"Hand {SIDES[s]}", b.hand(s)):
            mitten(m, b, s)
            m.socket(f"grip {SIDES[s]}", b.hand(s) + PALM * (s, 1, 1))
        with m.joint(f"Foot {SIDES[s]}", b.foot(s)):
            foot(m, b, s)
    m.socket("load", CARRY + V(0, 0.025, 0))
    m.socket("bubble", (0, b.height + 0.30 * b.scale, 0))
    return m


# Named key poses, relative to the wooden figure’s joints. Translation is in
# metres and rotation is yaw, pitch and roll in degrees. The head translates
# as well as turning so that it tilts about the centre of the ball.
POSES = {
    "stand": {
        "Head": {"rotation": [0.0, -22.0, 0.0], "translation": [0.0, 0.015786322, 0.055053449]},
    },
    "carry": {
        "Body": {"rotation": [0.0, 0.0, 0.0]},
        "Head": {"rotation": [0.0, -22.0, 0.0], "translation": [0.0, 0.015786322, 0.055053449]},
        "Hand L": {"translation": [0.003083364, 0.324676976, 0.468278983], "rotation": [136.918755023, -43.621321009, -164.133999521]},
        "Hand R": {"translation": [-0.003083364, 0.324676976, 0.468278983], "rotation": [-136.918755023, -43.621321009, 164.133999521]},
    },
    "run": {
        "Body": {"rotation": [8.0, 15.0, -3.0]},
        "Head": {"rotation": [-8.0, -37.0, 3.0], "translation": [-0.006822887, 0.029456873, 0.048547366]},
        "Hand L": {"translation": [0.003083364, 0.324676976, 0.611432788], "rotation": [136.683284168, -43.59915652, -164.950765707]},
        "Hand R": {"translation": [-0.003083364, 0.324676976, 0.611432788], "rotation": [-136.683284168, -43.59915652, 164.950765707]},
        "Foot L": {"translation": [-0.022761194, 0.03, 0.213955224], "rotation": [4.0, -32.0, 0.0]},
        "Foot R": {"translation": [0.018208955, 0.105, -0.213955224], "rotation": [-4.0, 62.0, 0.0]},
    },
    "chop": {
        "Body": {"rotation": [-6.0, -5.0, 4.0]},
        "Head": {"rotation": [2.0, -17.0, -7.0], "translation": [0.001947419, 0.010846571, 0.055766776]},
        "Hand L": {"translation": [-0.137439024, 0.558378468, 0.536791045], "rotation": [-14.289034432, -53.959841265, -39.79559155]},
        "Hand R": {"translation": [-0.068736585, 0.758676976, 0.201791045], "rotation": [109.485677923, -26.449203411, -128.018515297]},
        "Foot L": {"translation": [-0.004552239, 0.0, 0.045522388], "rotation": [6.0, 0.0, 0.0]},
        "Foot R": {"translation": [-0.004552239, 0.0, -0.063731343], "rotation": [-14.0, 0.0, 0.0]},
    },
    "mop": {
        "Body": {"rotation": [-14.0, 13.0, 4.0]},
        "Head": {"rotation": [4.0, -31.0, -4.0], "translation": [0.003611968, 0.024145263, 0.051653551]},
        "Hand R": {"translation": [0.076182077, 0.257988873, 0.352943089], "rotation": [164.168671214, -58.280204058, -146.506787066]},
        "Hand L": {"translation": [-0.396159372, -0.041732166, 0.481394963], "rotation": [47.697776997, -43.438677103, -108.722956987]},
        "Foot L": {"translation": [0.004552239, 0.0, 0.136567164], "rotation": [14.0, 0.0, 0.0]},
        "Foot R": {"translation": [-0.009104478, 0.02, -0.154776119], "rotation": [-24.0, 14.0, 0.0]},
    },
    "worktop": {
        "Head": {"rotation": [0.0, -22.0, 0.0], "translation": [0.0, 0.015786322, 0.055053449]},
        "Hand L": {"translation": [-0.018746341, 0.49843817, 0.386492537], "rotation": [25.572519414, -69.849963388, -57.656662311]},
        "Hand R": {"translation": [0.018746341, 0.49843817, 0.386492537], "rotation": [-25.572519414, -69.849963388, 57.656662311]},
    },
}

__all__ = ["BUILD", "CARRY", "EYES", "LOOKS", "NOD", "PALM", "POSES", "PARTS", "SIDES", "SPLAY", "TIP", "Build", "Player", "cos", "figure", "paint", "pi", "player", "sin", "tinted", "toward"]

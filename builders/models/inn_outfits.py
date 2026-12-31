"""Snap-on clothes for the inn player. Each piece is built in the player's rest pose."""

from handpaint import V, X, Y, Z, ease, lay, noise, np, pi, rot, shade, unit
from inn_hungry_chest import chest
from inn_outfit_motion import curtain_sway, feelers_sway, lampshade_sway, links_swing, plume_lift, valve_bob, yolk_bounce
from inn_player import BUILD, SIDES, mitten, paint
from inn_shapes import ball, limb
from inn_wear import Wear

CREAM = "e4c39b"
GOLD = "dc9e50"
WOOL = paint(19, deep=0.15)
BINDING = paint(26, deep=0.08)


def brass(s):
    x, y, z = s.n.T
    # One broad stroke on the turning wall, tapering off before the underside.
    stroke = ((x - 0.663) / 0.181)**2 + ((z - 0.012) / 0.46)**2
    light = np.exp(-0.81 * stroke) * ease(0.2, 0.45, y)
    base = lay(s.fill("ac7e47"), "79522a", ease(0.28, -0.59, y))
    return shade(lay(base, "f7ce90", light), 0.022 * noise(s.w, 48, 42))


def bright(s):
    return lay(brass(s), "ffd18f", (0.25 + 0.35 * ease(0.009, 0.001, s.edge)) * ease(0.96, 0.32, s.n[:, 1]))


def cowl(m, radius, cloth, n, rolled, binding=None, *, brow_depth=0.046):
    """A round face opening. The underside curves back under the chin for the mop hand."""
    angles = np.linspace(0, 2 * pi, n + 1)
    x, down = np.sin(angles), np.cos(angles)
    cut = 51 + 2 * np.maximum(-down, 0)**2 + 23 * ease(0.13, 0.89, down)

    if binding:
        cut -= 5.5 * np.maximum(-down, 0)**2

    def ring(r, a):
        z = r * np.cos(a)
        w = r * np.sin(a)
        # Round the brow forward to cover the hair when seen from behind.
        brow = np.maximum(-down, 0)**2 * ease(0.06, 0.212, z) * ease(0.292, radius, r)
        lip = (0.019 if binding else brow_depth) * brow
        row = np.column_stack((x * w, z + lip, down * w - 0.018 * brow))
        row[-1] = row[0]
        return row

    with m.at(R=rot(90, X)):
        arc = np.linspace(pi, np.radians(cut + 2), 13)
        rows = [ring(radius, a) for a in arc]
        rim = [ring(r, np.radians(cut + a)) for r, a in rolled]
        if binding:
            m.grid(rows, cloth, crease=180)
            m.grid([rows[-1], *rim], binding, mat="trim", crease=180)
        else:
            m.grid(rows + rim, cloth, crease=180)


def helmet(b=BUILD):
    """An open brass diving bell with two dark side ports and a raised crown."""
    m = Wear("hat", dict(main="ffffff", trim="ffffff"), b, sheet=(512, 512))
    with m.worn(), m.at(b.middle):
        cowl(m, 0.346, brass, 40, [
            (0.356, 2.5), (0.366, 1.4), (0.371, 0), (0.368, -2),
            (0.359, -3.8), (0.341, -4), (0.292, -3)], bright)
        with m.at(R=rot(21, X)), m.joint("Valve", (0, 0.320, 0)):
            m.lathe([(0.109, 0.292), (0.117, 0.309), (0.127, 0.343), (0.132, 0.386),
                     (0.126, 0.398), (0.112, 0.404), (0, 0.404)], 32, brass, crease=85)
        for s in (-1, 1):
            with m.at(R=rot(-90 * s, Z)):
                m.lathe([(0.102, 0.315), (0.115, 0.341), (0.114, 0.371), (0.102, 0.386),
                         (0.078, 0.386), (0.068, 0.374), (0.068, 0.365)], 24, bright, crease=85)
                m.lathe([(0.069, 0.369), (0, 0.369)], 24, "533518")
    valve_bob(m)
    return m


def collar(b=BUILD):
    """Rolled lower flange below the bell."""
    m = Wear("neck", dict(main="ffffff"), b)
    with m.worn(), m.at((0, b.neck, -0.043), scale=(0.977, 1, 1.21)):
        m.lathe([(0.125, -0.133), (0.183, -0.133), (0.204, -0.122), (0.211, -0.102),
                 (0.205, -0.081), (0.184, -0.065), (0.184, -0.018), (0.135, 0)], 36, brass, crease=100)
    return m


def gloves(b=BUILD):
    """Two thin rubber shells. In a pose, drive Glove L/R from Hand L/R in outfit space."""
    m = Wear("outfit", dict(main="ecb536", trim="d88e2d"), b)
    with m.worn():
        for s, side in SIDES.items():
            glove = m.part()
            mitten(glove, b, s, n=18)
            for patch in glove.patches:
                if patch.mat == "cuffs":
                    # The palm is rounded but the cuff has a straight edge.
                    patch.W += 0.022 * (patch.W - b.hand(s))
                patch.paint = BINDING
                patch.mat = "trim" if patch.mat == "cuffs" else "main"
            with m.joint(f"Glove {side}", b.hand(s)):
                m.place(glove, -0.018 * b.hand(s), scale=1.018)
    return m


def lampshade(b=BUILD):
    """Fourteen gathered folds taper from the scalloped binding to a rolled top ring."""
    m = Wear("hat", dict(main="835352", trim=GOLD), b, sheet=(512, 512))

    def lean(y):
        return 0.130 * np.clip((y - 0.025) / 0.505, 0, 1)**1.6

    def pleat(a, r, y):
        k = np.clip((r - 0.068) / 0.255, 0, 1)
        fold = np.cos(14 * a)
        radius = r + 0.014 * k**0.63 * fold
        return radius * np.sin(a), y - 0.010 * k * fold, radius * np.cos(a) + lean(y)

    def velvet(s):
        x, y, z = s.p.T
        a = np.arctan2(x, z - lean(y))
        return shade(WOOL(s), 0.08 * np.cos(14 * a) + 0.042 * noise(s.w, 85, 96))

    with m.worn(), m.joint("Crown", b.middle), m.at(b.middle, rot(-10, X) @ rot(-9, Z)), m.at((0, 0.193, 0)):
        m.lathe([(0.187, -0.026), (0.302, -0.020), (0.325, -0.008), (0.329, 0.011),
                 (0.321, 0.036), (0.287, 0.054)], 126, BINDING, mat="trim", shape=pleat, crease=115)
        m.lathe([(0.298, 0.038), (0.227, 0.175), (0.140, 0.371), (0.079, 0.53)],
                126, velvet, shape=pleat, crease=125)
        m.lathe([(0.073, 0.508), (0.089, 0.516), (0.096, 0.527), (0.091, 0.542),
                 (0.076, 0.549), (0.064, 0.539), (0, 0.536)], 36, WOOL, at=(0, 0, 0.130), crease=90)
    lampshade_sway(m)
    return m


def curtain(b=BUILD):
    """A narrow waist above a flared, star-covered curtain."""
    m = Wear("outfit", dict(main="4f5669", trim=GOLD), b)
    profile = [(0.164, 0.237), (0.158, 0.254), (0.172, 0.270), (0.203, 0.271), (0.344, 0.24),
               (0.415, 0.222), (0.480, 0.201), (0.538, 0.18), (0.594, 0.16), (0.655, 0.138)]

    def folds(a, r, y):
        k = np.clip((0.49 - y) / 0.32, 0, 1)
        fold = np.cos(12 * a)
        # Draw the curtain up in the middle to frame the running shoes.
        front = np.cos(a)
        draw = np.maximum(front, 0)**4
        lift = 0.026 + 0.178 * draw + 0.049 * np.maximum(-front, 0)**4
        r = r - 0.033 * draw * k**2
        return r + (0.004 + 0.011 * k) * fold, y + k**1.6 * lift - 0.009 * k * fold

    a = np.arange(10) * pi / 5
    star = np.column_stack((np.sin(a), -np.cos(a))) * np.tile([0.066, 0.034], 5)[:, None]
    with m.worn(), m.joint("Curtain", (0, 0.542, 0)):
        m.lathe([(r, y) for y, r in profile], 96, WOOL, shape=folds, crease=140)
        m.lathe([(0.12, 0.546), (0.17, 0.549), (0.182, 0.571), (0.183, 0.596), (0.144, 0.662)], 32, WOOL, crease=125)
        for side in (0, 180):
            for i in (-1, 0, 1):
                h = 0.478 if not i else 0.381
                r = np.interp(h, *zip(*profile)) + (0.024 if not i else 0.020)
                with m.at(R=rot(side + 36 * i, Y)), m.at((0, h, r), rot(74, X) @ rot(-7 * i, Y)):
                    m.prism(star, [(0, -0.027), (0, 0), (0.004, 0.006)], BINDING, mat="trim", bottom=False)
    curtain_sway(m)
    return m


def hood(b=BUILD):
    """A cream hood with tall, upright feelers."""
    m = Wear("hat", dict(main=CREAM), b)
    with m.worn(), m.at(b.middle):
        cowl(m, 0.324, WOOL, 34, [
            (0.329, 1.5), (0.337, 1), (0.345, 0), (0.344, -2),
            (0.339, -5), (0.323, -6), (0.291, -5)])
        with m.at(R=rot(18, X)):
            for s, side in SIDES.items():
                line = [(s * 0.103, 0.247, 0.043), (s * 0.125, 0.398, 0.044),
                        (s * 0.159, 0.522 + s * 0.012, 0.048 + s * 0.020)]
                limb(m, f"Feeler {side}", line, 2, lambda t: 0.044 - t * 0.009, lambda t: 0.044 - t * 0.009,
                     WOOL, n=10, rows=2, last=lambda part, p, axes: ball(part, p, 0.083, WOOL, n=20, crease=180))
    feelers_sway(m)
    return m


def shell(b=BUILD):
    """An offset plump spiral with the top curled out behind the hood."""
    m = Wear("back", dict(main="ffffff"), b, sheet=(512, 512))

    def spiral(s):
        x, y, z = s.p.T
        # Continue the spiral over the rounded shoulder of the coil.
        z = z - 0.043
        angle = np.arctan2(x, -z)
        radial = np.hypot(x, z)
        arc = radial + 0.67 * (0.269 - y)
        band = np.sin(2 * pi * arc / 0.217 + angle - 0.08) - 0.56
        colour = lay(s.fill("b2764d"), CREAM, ease(-0.03, 0.03, band))
        return shade(colour, 0.048 * noise(s.w, 42, 8) - 0.11 * ease(0.48, 0.0, np.abs(band)))

    # A thick coil with matching rolled edges on the inner and outer faces.
    profile = [(0.3 * np.cos(t), 0.268 * np.sin(t)) for t in np.linspace(-pi / 2, pi / 2, 20)]
    with m.worn():
        first = len(m.patches)
        m.lathe(profile, 56, spiral, at=(0.098, 0.541, -0.483), R=rot(-53, X), crease=180)
    for patch in m.patches[first:]:
        x, y, z = (patch.W + b.nodes["back"]).transpose(2, 0, 1)
        # Make room for the hood above and the returning left hand below.
        limit = -0.442 + 0.203 * ease(0.769, 0.503, y) + 0.011 * x*x
        limit -= 0.210 * ease(0.442, 0.717, y) * ((x - 0.098) / 0.310)**2
        limit -= 0.169 * ease(0.166, 0.290, x) * ease(0.626, 0.484, y)
        patch.W[:, :, 2] -= 0.032 * np.logaddexp(0, (z - limit) / 0.032)
    with m.worn():
        # Only the pad tucked against the tunic tapers.
        m.lathe([(0, 0), (0.088, 0), (0.126, 0.043), (0.135, 0.091),
                 (0.130, 0.119), (0.115, 0.157), (0, 0.157)],
                24, lambda s: s.fill("b2764d"), at=(0.046, 0.435, -0.157), R=rot(-90, X), crease=150)
    return m


def beret(b=BUILD):
    """A soft berry cap, pinched under one fold, with one unbroken curved plume."""
    m = Wear("hat", dict(main="934d4c", trim="ffe3ba"), b)

    def fold(a, r, h):
        k = r / 0.31
        pinch = ease(0.5, 1, np.sin(a - 0.54))
        w = r * (1 - 0.06 * pinch * np.exp(-((h - 0.206) / 0.03)**2))
        return (w * np.sin(a) + 0.031 * (h - 0.11) / 0.23,
                h - 0.032 * k * pinch + 0.018 * k * np.sin(2 * a + 0.47),
                w * np.cos(a) * 0.97)

    with m.worn(), m.at(b.middle, rot(-20, X) @ rot(-18, Z)):
        m.lathe([(0.148, 0.166), (0.202, 0.150), (0.242, 0.152), (0.281, 0.164),
                 (0.304, 0.188), (0.314, 0.222), (0.312, 0.253), (0.300, 0.282),
                 (0.275, 0.307), (0.235, 0.326), (0.176, 0.338), (0.127, 0.342),
                 (0.082, 0.337), (0.045, 0.312), (0, 0.304)],
                52, WOOL, shape=fold, crease=180)
        # One smooth arc. The two vanes curve down gently from a raised quill.
        rows = []
        angle = np.linspace(0, 2 * pi, 17)
        for t in np.linspace(0, 1, 27):
            center = V(-0.158 + 0.432 * t, 0.273 + 0.303 * t + 0.045 * np.sin(2 * pi * t), 0.065 - 0.112 * t)
            way = unit(V(0.432, 0.303 + 0.090 * pi * np.cos(2 * pi * t), -0.112))
            side = unit(np.cross(V(0, 1, 0.37), way))
            up = np.cross(way, side)
            w = 0.061 * np.sin(pi * t**1.15)**1.12
            u = np.cos(angle)
            h = 0.32 * np.sin(angle) - 0.3 * np.abs(u)**1.18
            rows.append(center + w * (np.outer(u, side) + np.outer(h, up)))

        def plume(s):
            x, _, z = s.p.T
            across = np.abs(z - 0.065 + 0.112 * (x + 0.158) / 0.432)
            vanes = np.cos(190 * (x - 0.64 * across))
            return shade(paint(25, deep=0.06)(s), 0.084 * vanes - 0.18 * ease(0.009, 0.001, across))

        with m.joint("Plume", rows[0][0]):
            m.grid(rows, plume, mat="trim", crease=130)
    plume_lift(m)
    return m


def lute(b=BUILD):
    """Pale soundboard facing out, with a dark bridge and three heavy gut strings."""
    m = Wear("back", dict(main="ffffff", trim="754229"), b, sheet=(512, 512))
    def grain(s):
        return shade(s.fill("d09a48"), 0.053 * noise(s.p, (43, 12, 43), 68, 2) - 0.07 * ease(0.0, -1.0, s.n[:, 1]))

    profile = [(-0.273, 0), (-0.266, 0.060), (-0.249, 0.110), (-0.215, 0.156),
               (-0.172, 0.191), (-0.119, 0.212), (-0.066, 0.219), (-0.005, 0.215),
               (0.052, 0.199), (0.107, 0.172), (0.166, 0.137), (0.222, 0.095),
               (0.276, 0.069), (0.300, 0.058)]
    with m.worn(), m.at((0.052, 0.480, -0.490), rot(180, Y) @ rot(-5, X) @ rot(-39, Z)):
        outline = [(s * r, -y) for s in (1, -1) for y, r in profile[::s] if r or s == 1]
        with m.at(R=rot(90, X)):
            m.prism(outline, [(0, -0.018), (0, 0), (0.007, 0.009)], WOOL, mat="trim", bottom=False)
            m.prism(outline, [(0.014, 0.008), (0.018, 0.014)], grain, bottom=False)
            m.lathe([(0.078, 0.014), (0.073, 0.019), (0, 0.019)], 36, "391e14", at=(0, 0, -0.021))
            m.slab((0, 0.014, 0.165), (0.158, 0.030, 0.049), WOOL, r=0.013, b=0.005, seg=3, mat="trim")
            m.slab((0, 0.003, -0.397), (0.125, 0.042, 0.390), WOOL, r=0.018, b=0.007, seg=3, mat="trim")
            m.slab((0, 0.042, -0.575), (0.125, 0.018, 0.027), WOOL, r=0.008, b=0.003, seg=2, mat="trim")
        with m.at((0, 0.575, 0.022), rot(-40, X)):
            m.slab((0, 0, 0), (0.131, 0.157, 0.063), WOOL, r=0.022, b=0.01, seg=4, mat="trim")
            for side in (-1, 1):
                for y in (0.044, 0.105):
                    m.lathe([(0.018, 0.058), (0.019, 0.081), (0.029, 0.092), (0.023, 0.109),
                             (0, 0.115)], 12, "d69446", at=(0, y, 0), R=rot(-side * 90, Z))
        for i in (-1, 0, 1):
            m.tube([(i * 0.041, -0.166, 0.046), (i * 0.035, 0.584, 0.05)], 0.0075, "ffebbc", 8, smooth=False)
        # A shallow bowl with round ribs behind the soundboard.
        a = np.linspace(-pi / 2, pi / 2, 19)
        rows = [np.column_stack((r * np.sin(a), np.full_like(a, y), -0.018 - 0.655 * r * np.cos(a))) for y, r in profile]
        m.grid(rows, grain, flip=True, crease=140)
        m.grid([rows[-1], np.tile([0, 0.300, -0.018], (len(a), 1))], grain)
    # A single leather sling passes around the tunic and under the bowl.
    with m.worn():
        a = np.linspace(-1.92, 1.92, 19)
        y = 0.399 - 0.044 * np.sin(a)
        x = (b.girth(y) - 0.005) * np.sin(a)
        z = (b.girth(y) + 0.004) * np.cos(a)
        path = [(-0.099, 0.532, -0.455), (-0.141, 0.498, -0.196),
                *np.column_stack((x, y, z)), (0.167, 0.355, -0.227), (0.134, 0.368, -0.453)]
        m.tube(path, 0.038, WOOL, mat="trim", n=10, ref=Y, squash=0.33,
               smooth=False, ends=(False, False), crease=180)
    return m


def knitted(s):
    """Staggered, sloping loops following the curved surface of the cap."""
    x, y, z = s.p.T
    u = x + 0.22 * z
    v = z - 0.22 * x
    stitch = np.abs((u / 0.048) % 1 - 0.5)
    ribs = np.cos(2 * pi * (v / 0.058 - 0.87 * stitch))
    yarn = 0.0225 * np.cos(2 * pi * stitch) - 0.034 * ribs
    return shade(WOOL(s), yarn)


def egg(b=BUILD):
    """The white follows the head, flopping down over one ear under the yolk."""
    m = Wear("hat", dict(main="f3d8b4", trim="e89816"), b, sheet=(640, 640))
    a = np.linspace(0, 2 * pi, 65)
    rim = np.radians(62 - 22 * np.cos(a) + 11 * np.sin(a) + 6 * np.cos(4 * a + 0.7) + 3 * np.sin(5 * a))
    rows = []
    for r, t in [(0.289, 0.91), (0.310, 0.985), (0.333, 1), (0.354, 0.985), (0.372, 0.947),
                 (0.381, 0.891), (0.384, 0.803), (0.383, 0.708), (0.382, 0.597), (0.381, 0.479),
                 (0.380, 0.368), (0.380, 0.260), (0.380, 0.166), (0.380, 0.078), (0.380, 0)]:
        phi = t * rim
        rows.append(np.column_stack((r * np.sin(phi) * np.sin(a), r * np.cos(phi), r * np.sin(phi) * np.cos(a))))
    with m.worn(), m.at(b.middle):
        m.grid(rows[:8], knitted, crease=180)
        m.grid(rows[7:], knitted, crease=180, planar=True)
        with m.at(R=rot(11, X) @ rot(6, Z)), m.at((0, 0.344, 0)), m.joint("Yolk"):
            m.lathe([(0.133, -0.010), (0.146, 0.008), (0.150, 0.030), (0.146, 0.052),
                     (0.133, 0.078), (0.113, 0.099), (0.090, 0.115), (0.064, 0.126),
                     (0.032, 0.132), (0, 0.134)], 40, knitted, mat="trim", crease=180)
    yolk_bounce(m)
    return m


def sausages(b=BUILD):
    """Pinched links wrapped around the neck with two loose tails."""
    m = Wear("neck", dict(main="bc643e"), b)

    def width(k):
        return 0.024 + 0.040 * abs(np.sin(2 * k * pi)) ** 0.44

    with m.worn():
        for i in range(4):
            a = np.linspace(i * pi / 2, (i + 1) * pi / 2, 17)
            line = np.column_stack((0.169 * np.sin(a), b.neck - 0.09 + 0.023 * np.maximum(np.cos(a), 0)**2, 0.208 * np.cos(a)))
            m.tube(line, [0.017, 0.018, 0.046, 0.058, 0.065, 0.068, 0.069, 0.069, 0.069,
                          0.069, 0.069, 0.068, 0.065, 0.058, 0.046, 0.018, 0.017],
                   knitted, 12, smooth=False, ends=(False, False), crease=140)
        for s, side in SIDES.items():
            line = [(s * 0.049, 0.572, -0.238), (s * 0.072, 0.424, -0.291),
                    (s * 0.081, 0.265 + 0.017 * s, -0.315)]
            limb(m, f"Link {side}", line, 2, width, width, knitted, n=10, rows=6, tip=1.4)
    links_swing(m)
    return m


OUTFITS = {
    "washing-up-diver": (helmet, collar, gloves),
    "hungry-chest": (chest,),
    "curtain-mage": (lampshade, curtain),
    "snail": (hood, shell),
    "lute": (beret, lute),
    "fried-egg": (egg, sausages),
}

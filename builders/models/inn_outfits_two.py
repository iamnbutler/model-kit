"""The ranger, knight, tuba, dragon, spare eye and doughnut for the inn player."""

from handpaint import V, X, Y, Z, catmull, ease, lay, noise, np, pi, rgb, rot, shade
from inn_outfit_motion import (bread_rattle, doughnut_bounce, horn_bob, scarf_flutter,
                               spare_eye_look, spoons_rattle, tail_swing)
from inn_outfits import BINDING, WOOL, cowl, knitted
from inn_player import BUILD
from inn_shapes import ball, limb
from inn_wear import Wear, brushed, paddle


def polished(base, dark, shine):
    """A stroke across the turning wall and a crescent on the broad flat parts."""
    def metal(s):
        x, y, z = s.n.T
        u, _, v = s.p.T
        band = ((x + 0.56) / 0.205)**2 + ((z - 0.1) / 0.97)**2
        gleam = np.exp(-0.91 * band)
        flat = ease(0.76, 0.96, y)
        crescent = np.exp(-((u + 0.137 - 1.7 * v**2) / 0.042)**2 - (v / 0.153)**4)
        colour = lay(s.fill(base), dark, ease(0.34, -0.84, y))
        return shade(lay(colour, shine, gleam * (1 - flat) + flat * crescent), 0.027 * noise(s.w, 54, 37))

    return metal


IRON = polished("a98b70", "694333", "f6d5ba")
HORN = polished("df9c40", "915624", "ffda89")
WOOD = brushed("a86b41", 23, 0.09)


def sash(m, b, direction, width, cloth):
    """Bend a broad diagonal strip around the pear-shaped waist."""
    def drape(a, r, y):
        h = 0.424 + 0.139 * direction * np.sin(a) + y
        # Bury the ends of the sling under the coils at the back.
        tuck = 0.025 * ease(-0.69, -0.96, np.cos(a)) if direction > 0 else 0
        return b.girth(h) + r - tuck, h

    m.lathe([(-0.007, -width), (0.010, -width), (0.017, -width + 0.01),
             (0.017, width - 0.01), (0.010, width), (-0.007, width)],
            48, cloth, shape=drape, crease=95)


def kerchief(b=BUILD):
    """The scarf gathers in a few long folds that converge at the knot."""
    m = Wear("hat", dict(main="bf5840"), b)
    a = np.linspace(0, 2 * pi, 57)
    edge = np.radians(70 - 24 * np.cos(a) + 5 * np.sin(a))
    knot = V(-0.103, 0.136, -0.268)
    rows = []
    for r, t in [(0.285, 0.965), (0.303, 1), (0.318, 0.984), (0.320, 0.938),
                 (0.317, 0.87), (0.316, 0.80), (0.315, 0.73), (0.315, 0.66),
                 (0.315, 0.59), (0.315, 0.52), (0.315, 0.45), (0.315, 0.38),
                 (0.315, 0.31), (0.315, 0.24), (0.315, 0.17), (0.315, 0.10), (0.315, 0)]:
        q = t * edge
        d = np.column_stack((np.sin(q) * np.sin(a), np.cos(q), np.sin(q) * np.cos(a)))
        across = d[:, 0] - 0.38 * d[:, 2]
        up = d[:, 1] + 0.51 * d[:, 2]
        angle = np.arctan2(up, across)
        gather = 0.015 * np.cos(14 * angle) * ease(0.23, -0.91, d[:, 2]) * ease(1, 0.81, t)
        rows.append(d * (r + gather[:, None]))
    with m.worn(), m.at(b.middle):
        m.grid(rows[:9], WOOL, crease=180)
        m.grid(rows[8:], WOOL, planar=True, crease=180)
        ball(m, knot, 0.082, WOOL, n=16, crease=180)

        def width(t):
            return 0.029 + 0.040 * np.sin(pi * t)**1.3

        for side, sign in (("L", 1), ("R", -1)):
            with m.at(knot, rot(-125 * sign, Z) @ rot(-26, X)):
                limb(m, f"Tie {side}", [(0, 0, 0), (0, 0.21, 0)], 2, width, width, WOOL,
                     n=9, rows=2, tip=1.55)
    scarf_flutter(m)
    return m


def baldric(b=BUILD):
    m = Wear("outfit", dict(main="975838"), b)
    with m.worn():
        sash(m, b, -1, 0.057, WOOL)
    return m


def quiver(b=BUILD):
    """Four tapered baguettes fanned above the leather case."""
    m = Wear("back", dict(main="8a5033", trim="ffdb86"), b, sheet=(512, 512))

    def crust(s):
        x, y, z = s.p.T
        # Three pale diagonal cuts on either side of each loaf.
        line = y - 0.68 * x * np.tanh(z * 130)
        cut = np.min([np.abs(line - h) for h in (0.075, 0.158, 0.241)], axis=0)
        slash = ease(1.10, 0.54, (cut / 0.017)**2 + (x / 0.031)**2)
        band = 0.10 * np.cos(np.arctan2(x, z) * 2) + 0.05 * noise(s.p, 62, 12)
        return lay(shade(s.fill("eeaf69"), band), "fff6cc", slash)

    with m.worn(), m.at((0.181, 0.228, -0.194), rot(-15, X) @ rot(-16, Z)):
        m.lathe([(0, 0), (0.076, 0), (0.088, 0.018), (0.104, 0.407),
                 (0.114, 0.416), (0.114, 0.441), (0.104, 0.448), (0.090, 0.448),
                 (0.085, 0.423), (0, 0.401)], 32, WOOL, crease=85)
        loaves = [(0.370, -0.054, 2, 11), (0.422, -0.045, 15, 8),
                  (0.385, 0.035, 16, 3), (0.347, 0.002, 19, -3)]
        for i, (h, depth, tilt, spread) in enumerate(loaves):
            with m.at(((i - 1.5) * 0.050, 0.44, depth), rot(tilt, X) @ rot(spread, Z)), m.joint(f"Loaf {i + 1}"):
                m.lathe([(0.025, -0.065), (0.037, 0), (0.041, 0.065), (0.042, h - 0.117),
                         (0.037, h - 0.068), (0.027, h - 0.035), (0.014, h - 0.011),
                         (0, h)], 20, crust, mat="trim", crease=180)
    bread_rattle(m)
    return m


def kettle(b=BUILD):
    """An upturned steel pot. The hole in the wooden handle is open all the way through."""
    m = Wear("hat", dict(main="ffffff"), b, sheet=(512, 512))
    with m.worn(), m.at(b.middle, rot(-8, X) @ rot(-8, Z)):
        m.lathe([(0.191, 0.142), (0.297, 0.127), (0.316, 0.131), (0.326, 0.148),
                 (0.319, 0.164), (0.304, 0.173), (0.263, 0.336), (0.248, 0.365),
                 (0.224, 0.384), (0.189, 0.398), (0.155, 0.396), (0, 0.390)], 48, IRON, crease=112)
        with m.at((0, 0.253, -0.279), rot(31, X)):
            ball(m, (0, 0, 0), 0.072, IRON, flat=(1.18, 0.97, 0.82), n=18)
            paddle(m, V(0, 0, 0), -Z, 0.307, (0.044, 0.062), 0.027, WOOD, hole=0.023)
    return m


def buckler(b=BUILD):
    """The little lid lies flat against the apron below the plate."""
    m = Wear("outfit", dict(main="ffffff"), b)
    with m.worn():
        for s in (-1, 1):
            line = [(s * 0.091, 0.411, 0.187), (s * 0.114, 0.515, 0.138),
                    (s * 0.126, 0.579, 0.073), (s * 0.093, 0.607, 0.019)]
            m.tube(line, 0.026, WOOD, 10, ref=X, squash=0.50, ends=(False, False))
        with m.at((0, 0.447, 0.183), rot(65, X)):
            m.lathe([(0, 0), (0.159, 0), (0.177, 0.013), (0.177, 0.032),
                     (0.164, 0.050), (0.147, 0.048), (0.140, 0.040), (0.136, 0.052),
                     (0.081, 0.073), (0, 0.082)], 32, IRON, crease=88)
            m.lathe([(0.037, 0.073), (0.034, 0.092), (0.044, 0.106),
                     (0.043, 0.12), (0.032, 0.127), (0, 0.129)], 24, IRON, crease=120)
    return m


def spoons(b=BUILD):
    """Two long wooden spoons crossed on the back."""
    m = Wear("back", dict(main="ffffff"), b)
    maple = brushed("d9a86c", 14)

    def hollow(s):
        x, y, z = s.p.T
        inside = ease(0.093, 0.061, np.hypot(x, z)) * ease(-0.029, -0.006, y)
        return lay(maple(s), "8e512e", inside)

    with m.worn():
        for name, side in (("L", -1), ("R", 1)):
            pivot = V(0, 0.376, -0.255 + side * 0.019)
            with m.joint(f"Spoon {name}", pivot), m.at(pivot, rot(-27, X) @ rot(35 * side, Z)):
                m.tube([(0, -0.237, 0), (0, 0.262, 0)], 0.031, maple, 12, squash=0.69, ref=X, smooth=False)
                with m.at((0, 0.313, -0.018), rot(-39, X), (1.12, 1.33, 1.73)):
                    m.lathe([(0, -0.037), (0.061, -0.028), (0.093, -0.009), (0.107, 0.012),
                             (0.101, 0.024), (0.082, 0.022), (0.066, 0.006),
                             (0.038, -0.004), (0, -0.009)], 24, hollow, crease=125)
    spoons_rattle(m)
    return m


HORN_CENTRE = V(0, 0.382, -0.312)
HORN_PLANE = rot(51, X)


def sling(b=BUILD):
    """The back of the sling shows through the gaps between turns."""
    m = Wear("outfit", dict(main="905438", trim="68622c"), b)
    with m.worn():
        sash(m, b, 1, 0.038, WOOL)
        with m.at(HORN_CENTRE, HORN_PLANE), m.at((0, 0, 0.037), rot(90, X)):
            m.lathe([(0, -0.024), (0.220, -0.024), (0.249, -0.019), (0.259, -0.005),
                     (0.256, 0.013), (0.221, 0.040), (0.156, 0.062), (0, 0.073)],
                    36, WOOL, mat="trim", crease=180)
    return m


def tuba(b=BUILD):
    """Three brass turns rising to one big flared bell."""
    m = Wear("back", dict(main="ffffff"), b, sheet=(512, 512))

    def throat(s):
        return lay(HORN(s), "703606", ease(-0.019, -0.266, s.p[:, 1]))

    with m.worn(), m.joint("Horn", HORN_CENTRE):
        flare = V(0.179, 1.434, -0.183)
        axis = rot(41, X) @ rot(-3, Z)
        with m.at(flare, axis):
            m.lathe([(0.052, -0.397), (0.068, -0.397), (0.071, -0.383),
                     (0.064, -0.334), (0.083, -0.262), (0.111, -0.174),
                     (0.151, -0.105), (0.20, -0.052), (0.256, -0.029), (0.274, -0.016),
                     (0.274, -0.004), (0.264, 0.006), (0.251, 0.006)], 28, HORN, crease=86)
            m.lathe([(0.251, 0.006), (0.204, -0.015), (0.143, -0.056), (0.097, -0.120),
                     (0.061, -0.21), (0.044, -0.32), (0, -0.374)], 28, throat, crease=180)
        # Wind outward on a plane facing the room camera when walking away.
        a = np.linspace(-5.86 * pi, 0, 78)
        radius = 0.101 + 0.079 * (ease(-3.98 * pi, -3.65 * pi, a) + ease(-1.98 * pi, -1.65 * pi, a))
        coil = HORN_CENTRE + np.column_stack((radius * np.cos(a), radius * np.sin(a), 0 * a)) @ HORN_PLANE.T
        neck = catmull([coil[-2], coil[-1], V(0.248, 0.499, -0.274), V(0.222, 0.628, -0.297),
                        V(0.232, 0.758, -0.379), V(0.215, 0.897, -0.458), V(0.167, 1.019, -0.495),
                        flare - 0.415 * axis[:, 1], flare - 0.342 * axis[:, 1]], 2)
        path = [*coil[:-2], *neck]
        widths = [0.027 + 0.003 * t for t in np.linspace(0, 1, len(coil) - 2)]
        widths.extend(np.interp(np.arange(len(neck)), [0, 4, 10], [0.032, 0.042, 0.061]))
        m.tube(path, widths, HORN, 8, smooth=False, ends=(True, False), crease=155)
    horn_bob(m)
    return m


def spike(m, at, radius, height, R):
    """A rounded little stuffed spike."""
    with m.at(at, R, (radius, height, radius)):
        m.lathe([(0.58, -0.15), (0.90, 0.0), (1, 0.18), (0.91, 0.43),
                 (0.66, 0.77), (0.38, 0.94), (0, 1)], 18, BINDING, mat="trim", crease=180)


def crest(b=BUILD):
    m = Wear("hat", dict(main="868441", trim="ee9136"), b)
    with m.worn(), m.at(b.middle):
        cowl(m, 0.334, WOOL, 40, [
            (0.336, 1.5), (0.337, 1), (0.338, 0), (0.336, -2),
            (0.331, -4), (0.319, -5), (0.291, -4)], brow_depth=0.081)
        for i, a in enumerate((15, -17, -45, -76)):
            r = 0.103 - 0.011 * i
            R = rot(a, X)
            spike(m, R @ (0.314 * Y), r, r * 1.80, R)
    return m


def belly(b=BUILD):
    """A soft oval panel on the dragon's tummy."""
    m = Wear("outfit", dict(main="e6be83"), b)
    with m.worn():
        ball(m, (0, 0.417, 0.151), 0.151, WOOL, flat=(1.03, 1.18, 0.54), n=24,
             R=rot(11, X), crease=180)
    return m


def tail(b=BUILD):
    m = Wear("back", dict(main="868441", trim="ee9136"), b)
    line = [(0, 0.408, -0.148), (0.011, 0.398, -0.281), (0.046, 0.316, -0.432),
            (0.098, 0.29, -0.493), (0.157, 0.306, -0.550)]
    scales = [(V(0.021, 0.462, -0.341), 0.049), (V(0.047, 0.391, -0.438), 0.047),
              (V(0.106, 0.327, -0.500), 0.034)]

    def width(t):
        return 0.169 - 0.133 * t**1.61

    def ridge(i):
        at, size = scales[i]
        spike(m, at, size, 1.43 * size, rot(-25, X))

    with m.worn():
        limb(m, "Tail", line, 3, width, lambda t: 0.80 * width(t), WOOL, n=16, rows=5, tip=1.4, inner=ridge)
    tail_swing(m)
    return m


def eyeball(b=BUILD):
    """A round eye looking up from a plum hood."""
    m = Wear("hat", dict(main="ffffff", trim="90627d"), b, sheet=(512, 512))

    def eye(s):
        x, y, z = s.p.T
        radius = np.hypot(x, z)
        ivory = shade(s.fill("f1ddbf"), 0.032 * noise(s.p, 24, 15))
        amber = lay(s.fill("e69a2a"), "b76016", 0.44 * ease(0.083, 0.155, radius))
        colour = lay(ivory, amber, ease(0.178, 0.172, radius) * (y > 0))
        colour = lay(colour, "34211c", ease(0.086, 0.081, radius) * (y > 0))
        return lay(colour, "fff9e2", ease(0.018, 0.014, np.hypot(x - 0.039, z + 0.042)) * (y > 0))

    with m.worn(), m.at(b.middle):
        centre = V(0, 0.386, -0.025)
        with m.joint("Gaze", centre):
            ball(m, centre, 0.286, eye, n=32, R=rot(30, X), crease=180)

        # Two spherical lids stow just under the ivory. They roll over it to meet above the pupil.
        span = np.linspace(pi / 2, -pi / 2, 21)
        for name, start, end in (("Front", 115, 225), ("Back", -183, -85)):
            with m.joint(f"Lid {name}", centre), m.at(centre):
                arcs = np.radians(np.linspace(start, end, 9))
                lid = [0.278 * np.column_stack((np.sin(span), np.cos(span) * np.cos(a),
                                               np.cos(span) * np.sin(a))) for a in arcs]
                m.grid(lid, WOOL, mat="trim", crease=180)
        a = np.linspace(0, 2 * pi, 37)
        rear = (1 - np.cos(a)) / 2
        rows = []
        # Lift the lid over the back of the ball and roll the front into the hairline.
        for rf, yf, rb, yb in [(0.152, 0.211, 0.206, -0.149), (0.199, 0.204, 0.261, -0.165),
                               (0.212, 0.206, 0.300, -0.150), (0.222, 0.221, 0.329, -0.104),
                               (0.224, 0.239, 0.343, -0.029), (0.222, 0.248, 0.342, 0.078),
                               (0.218, 0.253, 0.336, 0.193), (0.213, 0.256, 0.321, 0.316),
                               (0.206, 0.256, 0.308, 0.413), (0.200, 0.253, 0.286, 0.471),
                               (0.185, 0.240, 0.267, 0.484), (0.162, 0.231, 0.237, 0.451)]:
            r = rf + (rb - rf) * rear + 0.054 * np.sin(a)**2
            h = yf + (yb - yf) * rear
            rows.append(np.column_stack((r * np.sin(a), h, r * np.cos(a))))
        m.grid(rows, WOOL, mat="trim", crease=180)
    spare_eye_look(m)
    return m


def doughnut(b=BUILD):
    """A knitted ring with a wavy layer of berry icing and five woolly sprinkles."""
    m = Wear("hat", dict(main="ffffff"), b, sheet=(512, 512))

    def yarn(colour):
        tint = rgb(colour) / 255
        def stitch(s):
            wool = WOOL(s)
            return (wool + 1.7 * (knitted(s) - wool)) * tint
        return stitch

    with (m.worn(), m.at(b.middle - 0.076 * Z, rot(9, X) @ rot(-6, Z)),
          m.joint("Doughnut", (0, 0.191, -0.031)), m.at((0, 0.303, -0.031), scale=(1, 1.25, 1))):
        loop = np.linspace(-pi - 0.50, 0.65, 10)
        m.lathe([(0.245 + 0.119 * np.cos(a), 0.115 * np.sin(a)) for a in loop],
                40, yarn("e8a345"), crease=180)

        def drop(a, r, h):
            wave = np.cos(8 * a) + 0.24 * np.cos(5 * a)
            side = ease(0.29, 0.35, r)
            return r + side * 0.004 * wave, h - side * ease(0.10, 0.0, h) * (-0.011 + 0.032 * wave)

        m.lathe([(0.337, 0.019), (0.359, 0.008), (0.372, 0.018), (0.376, 0.046),
                 (0.356, 0.086), (0.310, 0.122), (0.248, 0.137), (0.189, 0.125),
                 (0.144, 0.098), (0.118, 0.061), (0.114, 0.032), (0.132, 0.010)],
                56, yarn("f38788"), shape=drop, crease=180)
        for i, colour in enumerate(("7da9e7", "f6ba47", "93b747", "7da9e7", "f6ba47")):
            with m.at(R=rot(25 + i * 72, Y)), m.at((0, 0.145, 0.244), rot(17 if i % 2 else -19, Y)):
                m.tube([(-0.038, 0, 0), (0.038, 0, 0)], 0.033, brushed(colour), 8, crease=180)
    doughnut_bounce(m)
    return m


OUTFITS = {
    "bread-ranger": (kerchief, baldric, quiver),
    "pot-lid-knight": (kettle, buckler, spoons),
    "tuba": (sling, tuba),
    "dragon": (crest, belly, tail),
    "spare-eyeball": (eyeball,),
    "doughnut": (doughnut,),
}

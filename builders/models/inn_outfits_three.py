"""Snap-on outfits for the inn, from the chimney sweep to the pea pod."""

from handpaint import V, X, Y, Z, ease, lay, noise, np, pi, rot, shade, sin, tau, unit
from inn_motion import Rig, thud
from inn_outfits import BINDING, WOOL, cowl
from inn_outfits_two import WOOD
from inn_player import BUILD
from inn_shapes import ball, limb
from inn_wear import Wear, brushed


def felt(s):
    """A little ash gathers on the upper surfaces of the felt."""
    high = ease(0.28, 0.95, s.n[:, 1])
    ash = 0.091 * noise(s.w, 81, 21, 2) + 0.028 * noise(s.w, 133, 14)
    return shade(WOOL(s), ash - 0.049 + 0.032 * high)


def stovepipe(b=BUILD):
    m = Wear("hat", dict(main="716254", trim="473c38"), b, sheet=(512, 512))

    def crown(a, r, h):
        return r * np.sin(a), h, r * np.cos(a) + 0.055 * ease(0.235, 0.471, h)

    with m.worn(), m.at(b.middle - 0.039 * Z, rot(9, X) @ rot(6, Z)):
        m.lathe([(0.182, 0.192), (0.295, 0.191), (0.344, 0.204), (0.354, 0.218),
                 (0.350, 0.232), (0.336, 0.240), (0.272, 0.233), (0.221, 0.234),
                 (0.203, 0.349), (0.221, 0.466), (0.217, 0.482), (0.202, 0.491),
                 (0.174, 0.493), (0, 0.496)], 48, felt, crease=74, shape=crown)
        m.lathe([(0.211, 0.221), (0.226, 0.235), (0.220, 0.298), (0.213, 0.305),
                 (0.203, 0.305)], 44, WOOL, mat="trim", crease=92, shape=crown)
    return m


def soot(b=BUILD):
    """A short bell of felt above the hands."""
    m = Wear("neck", dict(main="584a44"), b)

    def cape(a, r, y):
        return r * 0.827 * np.sin(a), y, r * 1.091 * np.cos(a) - 0.013

    with m.worn():
        m.lathe([(0.112, 0.572), (0.210, 0.450), (0.232, 0.377), (0.251, 0.362),
                 (0.265, 0.369), (0.270, 0.390), (0.266, 0.425), (0.238, 0.511),
                 (0.209, 0.548), (0.168, 0.578), (0.100, 0.578)],
                52, felt, shape=cape, crease=180)
    return m


def fluebrush(b=BUILD):
    """Five stacked courses of stiff fibres down a twisted iron core."""
    m = Wear("hair", dict(main="ffffff"), b, sheet=(512, 512))
    base = V(-0.335, 0.047, -0.122)
    rake = rot(30, X) @ rot(6, Z)

    def bristle(s):
        strand = 0.104 * np.sin(s.a * 117) + 0.187 * noise(s.p, 166, 19, 2)
        tip = ease(0.119, 0.140, s.r + 0.013 * np.sin(s.a * 94)) * ease(0.040, 0.081, s.y)
        strand += 0.209 * np.cos(s.a * 86) + 0.145 * np.cos(s.a * 51)
        return shade(lay(s.fill("483126"), "edb874", tip), strand)

    def tufts(a, r, y):
        tip = ease(0.048, 0.114, r)
        return r + 0.011 * tip * np.cos(15 * a), y + 0.008 * tip * np.sin(13 * a)

    with m.worn(), m.at(b.middle):
        grip = V(-0.078, -0.192, -0.492)
        m.tube([(0.079, -0.302, -0.539), grip], 0.039, WOOD, n=10, ref=X)
        with m.joint("Spring", grip):
            core = [grip, (-0.195, -0.109, -0.385), (-0.302, -0.048, -0.232),
                    base, base + rake @ (0.561 * Y)]
            m.tube(core, 0.024, brushed("46372d"), n=10, steps=4, ref=X)
            for phase in (0, pi):
                wire = []
                for t in np.linspace(0, 1, 26):
                    ang = phase + t * tau * 3
                    center = np.array([np.interp(t * 3, np.arange(4), c) for c in np.array(core[:4]).T])
                    wire.append(center + 0.021 * (np.cos(ang) * unit(X + Y) + sin(ang) * unit(Y - Z)))
                m.tube(wire, 0.016, brushed("988372", 26), n=6, smooth=False, ends=(False, False))
            with m.joint("Bristles", base), m.at(base, rake, (0.93, 1.34, 0.93)):
                for i in range(5):
                    m.lathe([(0.022, 0.002), (0.131, -0.001), (0.143, 0.017),
                             (0.146, 0.078), (0.020, 0.071)], 30, bristle,
                            at=(0, i * 0.086, 0), R=rot(13 * i, Y), shape=tufts, crease=60)

    def bounce(t):
        q = 2 * tau * t / 0.8
        after = t % 0.4
        shiver = sin(5 * q) * (1 - ease(0.025, 0.195, after))
        return {"Spring": {"r": (0, 2.1 * sin(q - pi / 2), 0.48 * sin(q))},
                "Bristles": {"r": (0, 1.28 * shiver, 0.33 * shiver)}}

    rig = Rig(m)
    rig.add("Stride", 0.8, 60, bounce)
    rig.write()
    return m


def kraken(b=BUILD):
    """A sleeping baby with two little crescent eyelids."""
    m = Wear("hat", dict(main="e7836a", trim="422626"), b)
    with m.worn(), m.at(b.middle - 0.076 * Z), m.at((0, 0.407, 0.056), rot(5, X)):
        ball(m, (0, 0, 0), 0.316, WOOL, n=40, flat=(1, 0.942, 1.013), crease=180)
        for side in (-1, 1):
            with m.at(R=rot(side * 24, Y)), m.at((0, 0, 0.084)):
                m.tube([(-0.045, 0.047, 0.222), (-0.031, 0.023, 0.232), (0, 0.013, 0.236),
                        (0.031, 0.023, 0.232), (0.045, 0.047, 0.222)],
                       [0.003, 0.010, 0.012, 0.010, 0.003], BINDING, 8, mat="trim", crease=180)
    return m


def tentacles(b=BUILD):
    """Three pairs of increasing length. The last two trail down behind the shoulders."""
    m = Wear("hair", dict(main="ffffff"), b, sheet=(512, 512))
    coral = brushed("e7836a", 13)

    def lining(s):
        cream = ease(0.34, 0.57, s.v) * ease(-0.38, 0.25, np.cos(s.u * tau))
        return lay(coral(s), "ffdaa7", cream)

    def trailing(m, at, axes):
        with m.joint(f"Hook {side}", at):
            path = [at + V(x * side, y, z) for x, y, z in [
                (-0.007, -0.026, 0.040), (0, 0, 0), (0.026, 0.021, -0.028),
                (0.059, 0.040, -0.037), (0.082, 0.059, -0.022),
                (0.088, 0.074, 0.002), (0.075, 0.086, 0.023), (0.055, 0.097, 0.020),
                (0.047, 0.102, 0.008), (0.058, 0.104, 0)]]
            m.tube(path, [0.052, 0.054, 0.046, 0.038, 0.030, 0.023, 0.017, 0.014, 0.009, 0],
                   lining, 10, smooth=False, ends=(False, False), ref=-Z, crease=180)

    with m.worn(), m.at(b.middle - 0.076 * Z):
        for side in (-1, 1):
            sign = V(side, 1, 1)
            for bearing, tip in [(45, V(0.181, 0.202, 0.193)), (95, V(0.342, 0.112, -0.148))]:
                start = rot(bearing, Y) @ (0.196 * Z)
                mid = 0.46 * start + 0.54 * tip
                plane = rot(-24 if bearing == 45 else -79, X)
                path = [start + 0.379 * Y, V(mid[0], 0.299, mid[2]), tip + 0.063 * Y]
                path += [tip + plane @ V(*point) for point in [
                    (0, 0, 0), (0.007, -0.031, 0.021), (0.032, -0.046, 0.040),
                    (0.060, -0.044, 0.052), (0.079, -0.023, 0.064),
                    (0.076, 0.001, 0.073), (0.061, 0.016, 0.081),
                    (0.044, 0.012, 0.085), (0.040, -0.001, 0.090), (0.049, -0.008, 0.094)]]
                m.tube(np.array(path) * sign, [0.092, 0.105, 0.094, 0.072, 0.056, 0.047,
                       0.036, 0.029, 0.023, 0.016, 0.012, 0.008, 0], lining, 12,
                       ref=-X * side, smooth=False, ends=(False, False), crease=180)
            rear = np.array([(0.106, 0.351, -0.146), (0.119, 0.287, -0.245),
                             (0.108, 0.207, -0.312), (0.114, 0.147, -0.366)]) * sign
            limb(m, f"Tentacle {side}", rear, 2, lambda t: 0.099 - 0.043 * t,
                 lambda t: 0.092 - 0.039 * t, coral, n=12, rows=5, last=trailing)

    def sway(t):
        q = tau * t / 0.8 - pi / 2
        pose = {}
        for s in (-1, 1):
            pose[f"Tentacle {s} 1"] = {"r": (4 * sin(q), 2 * sin(2 * q), 0)}
            pose[f"Tentacle {s} 2"] = {"r": (7 * sin(q - 0.74), 0, 0)}
        return pose

    def curl(t):
        bend = thud(t, 1.72, 0.97, 29)
        return {"Hook 1": {"r": (bend, 0.32 * bend, 0)}}

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, sway)
    rig.add("Curl", 3.2, 30, curl)
    rig.write()
    return m


def jellymould(b=BUILD):
    m = Wear("hat", dict(main="ffffff"), b, sheet=(512, 512))

    def copper(s):
        turn = ease(0.31, -0.8, s.n[:, 1])
        area = ((s.x + 0.162) / 0.077)**2 + ((s.z + 0.090) / 0.159)**2
        base = lay(s.fill("ca7c46"), "8d4b2a", turn)
        return lay(base, "ffd694", 0.5 * np.exp(-area))

    def flutes(a, r, h):
        fold = np.cos(a * 10)
        return r + 0.012 * fold * ease(0.073, 0.16, r), h - 0.007 * fold * ease(0.08, 0.26, r)

    with m.worn(), m.at(b.middle + 0.051 * Y, rot(3, X), (0.966, 0.917, 0.966)):
        m.lathe([(0.202, 0.143), (0.276, 0.121), (0.299, 0.111), (0.314, 0.114),
                 (0.321, 0.128), (0.320, 0.145), (0.289, 0.268), (0.259, 0.329),
                 (0.226, 0.368), (0.184, 0.394), (0.147, 0.403), (0.081, 0.398)],
                100, copper, shape=flutes, crease=180)
        m.lathe([(0.092, 0.385), (0.110, 0.399), (0.106, 0.417), (0.093, 0.424),
                 (0, 0.425)], 32, copper, crease=95)
    return m


def besoms(b=BUILD):
    """Flat wings of straw that turn with the helmet."""
    m = Wear("hair", dict(main="e6ad4c", trim="ffffff"), b, sheet=(512, 512))

    def straw(s):
        angle = np.arctan2(s.x, s.y + 0.084)
        return shade(WOOL(s), 0.084 * np.cos(96 * angle) + 0.043 * noise(s.p, (120, 8, 64), 22))

    def fan(a, r, y):
        x = r * np.sin(a)
        return x, y - 1.34 * x*x, r * np.cos(a) * (1 - 0.745 * ease(0.05, 0.254, y))

    with m.worn(), m.at(b.middle):
        for side in (-1, 1):
            turn = rot(23, X) @ rot(-side * 15, Z)
            with m.at((side * 0.249, 0.111, -0.082), turn, (1, 1.91, 1)), m.joint(f"Straw {side}"):
                m.lathe([(0, -0.012), (0.062, 0.004), (0.076, 0.033), (0.089, 0.095),
                         (0.136, 0.187), (0.169, 0.292), (0.167, 0.307), (0.151, 0.311),
                         (0, 0.315)], 40, straw, shape=fan, crease=142)
                for h, r in [(0.060, 0.100), (0.108, 0.113)]:
                    m.lathe([(r - 0.026, h - 0.021), (r - 0.009, h - 0.020), (r, h - 0.010),
                             (r, h + 0.010), (r - 0.009, h + 0.020), (r - 0.026, h + 0.021)],
                            16, brushed("bd7534"), mat="trim", crease=160)
            # Both handles follow the helmet so the bindings stay closed even at full turn.
            foot = V(0, -0.321, -0.391 + side * 0.023)
            m.tube([foot - V(side * 0.018, 0.023, 0.012), foot,
                    (side * 0.185, -0.108, -0.280), (side * 0.254, 0.135, -0.092)],
                   0.026, WOOD, 10, ref=X, steps=2, mat="trim")
    def quiver(t):
        q = tau * t / 0.8
        return {f"Straw {s}": {"r": (0, 0.83 * sin(4 * q + s), s * 0.47 * sin(2 * q))}
                for s in (-1, 1)}

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, quiver)
    rig.write()
    return m


def snug(m, radius, cloth, rim, brow):
    """Keep the dome full, thinning to a narrow turned edge under the chin for Walk and Reach."""
    hood = m.part()
    cowl(hood, radius, cloth, 40, rim, brow_depth=brow)
    for patch in hood.patches:
        p = patch.W
        r = np.linalg.norm(p, axis=2)
        cheek = ease(0.085, -0.080, p[:, :, 1])
        chin = ease(-0.090, -0.232, p[:, :, 1])
        limit = radius + 0.081 - (radius + 0.081 - 0.324) * cheek - 0.021 * chin
        patch.W *= np.minimum(1, limit / r)[:, :, None]
    m.place(hood)


def axolotl(b=BUILD):
    """A soft hood with bead eyes on the crown."""
    m = Wear("hat", dict(main="f1a69c", trim="4a2924"), b, sheet=(512, 512))
    with m.worn(), m.at(b.middle):
        snug(m, 0.334, WOOL, [(0.336, 1.5), (0.337, 1), (0.338, 0), (0.336, -2),
                             (0.331, -4), (0.319, -5), (0.291, -4)], brow=0.081)
        for side in (-1, 1):
            ball(m, (side * 0.143, 0.242, 0.209), 0.030, BINDING, n=14,
                 R=rot(side * 34, Y) @ rot(47, X), flat=(1, 0.53, 1), mat="trim", crease=180)
    return m


def gills(b=BUILD):
    """Three plump, lobed leaves each side, spreading across the top and down the cheeks."""
    m = Wear("hair", dict(main="e57269"), b)
    a = np.linspace(0, 2 * pi, 11)
    with m.worn(), m.at(b.middle + V(0, 0.057, 0.038)):
        for side in (-1, 1):
            for angle, root, length in [(32, (0.115, 0.169, -0.181), 0.287),
                                        (4, (0.165, 0.143, -0.137), 0.291),
                                        (-22, (0.165, 0.143, -0.103), 0.283)]:
                with m.at(root * V(side, 1, 1), rot(-56, X) @ rot(side * (angle - 90), Z)):
                    rows = []
                    for t in np.linspace(0, 1, 20):
                        w = (0.047 + 0.022 * np.sin(t * pi)) * np.sqrt(1 - t**8)
                        lobes = 0.839 + 0.161 * np.cos(8 * pi * (t - 0.109))
                        x = w * lobes * np.sin(a)
                        y = length * t + abs(x) * 0.34
                        z = 0.60 * w * np.cos(a)
                        rows.append(np.column_stack((x, y, z)))
                    m.grid(rows, WOOL, crease=180)
    return m


def bib(b=BUILD):
    m = Wear("outfit", dict(main="f5c7ad"), b)
    with m.worn():
        ball(m, (0, 0.415, 0.162), 0.151, WOOL, flat=(1.08, 1.17, 0.48), n=24,
             R=rot(11, X), crease=180)
    return m


def newt(b=BUILD):
    """A broad paddle with a pale stripe. The tip follows the base a fraction of a step later."""
    m = Wear("back", dict(main="ffffff"), b)
    line = [(0, 0.409, -0.141), (0.014, 0.365, -0.230), (0.054, 0.340, -0.319),
            (0.119, 0.334, -0.401), (0.199, 0.347, -0.478)]

    def fin(s):
        up = ease(0.829, 0.955, s.n[:, 1])
        return lay(brushed("e79389", 19)(s), "f5b9a5", up)

    def wide(t):
        return 0.150 * (1 - 0.928 * t**1.83)**0.76

    def paddle(t):
        q = t * tau / 0.8
        return {f"Paddle {i + 1}": {"r": (1.4 * sin(2 * q - i), sway * sin(q - i * 0.76), 0)}
                for i, sway in enumerate((4, 7, 11))}

    with m.worn():
        limb(m, "Paddle", line, 3, wide, lambda t: 0.40 * wide(t), fin, n=20, rows=6, tip=2.4)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, paddle)
    rig.write()
    return m


def boater(b=BUILD):
    """Coiled straw tilted back from the hairline, with a broad crimson hatband."""
    m = Wear("hat", dict(main="e2ad67", trim="a43136"), b, sheet=(512, 512))

    def straw(s):
        coil = np.cos(477 * (s.r + 0.92 * s.y))
        return shade(WOOL(s), 0.046 * coil + 0.058 * noise(s.w, 142, 17))

    def bob(t):
        q = tau * t / 0.8
        return {"Boater": {"r": (0, 1.1 * sin(2 * q), 1.7 * sin(q)), "t": 0.005 * sin(2 * q) * Y}}

    with m.worn(), m.at(b.middle, rot(5, X) @ rot(-16, Z)), m.joint("Boater", (0, 0.244, 0)):
        m.lathe([(0.145, 0.228), (0.241, 0.230), (0.268, 0.237),
                 (0.280, 0.246), (0.280, 0.257), (0.270, 0.266),
                 (0.183, 0.258), (0.175, 0.260), (0.170, 0.374),
                 (0.159, 0.387), (0.136, 0.393), (0, 0.394)], 56, straw, crease=110)
        m.lathe([(0.167, 0.254), (0.182, 0.260), (0.180, 0.333),
                 (0.176, 0.340), (0.165, 0.341)], 52, BINDING, mat="trim", crease=94)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, bob)
    rig.write()
    return m


def accordion(b=BUILD):
    """A small box worn between the arms, keyboard facing up towards the player."""
    m = Wear("back", dict(main="ffffff", trim="ab3936"), b, sheet=(512, 512))
    ivory = brushed("ffe5b6", 25)

    def folds(s):
        return shade(WOOL(s), 0.147 * np.cos(s.p[:, 0] * pi / 0.019))

    def wheeze(t):
        dx = 0.009 * sin(2 * tau * t / 0.8)
        return {"Bellows": {"s": (1 + dx / 0.114, 1, 1)},
                "Keys": {"t": dx * X}, "Buttons": {"t": -dx * X}}

    with m.worn(), m.at((0, 0.438, -0.263), rot(47, X)):
        with m.joint("Bellows"):
            ribs = []
            for i in range(-6, 7):
                y = 0.149 - 0.015 * (i % 2)
                z = 0.051 - 0.017 * (i % 2)
                ribs.append([(0.019 * i, j * y, k * z)
                             for j, k in [(1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1)]])
            m.grid(np.array(ribs).transpose(1, 0, 2), folds, mat="trim", crease=40)
        for side in (-1, 1):
            with m.at((side * 0.154, 0, 0)), m.joint("Keys" if side == 1 else "Buttons"):
                m.box((0, -0.152, 0), (0.095, 0.304, 0.106), WOOD, b=0.015)
                if side == 1:
                    for i in range(5):
                        m.box((0, -0.124 + i * 0.050, -0.053), (0.079, 0.047, 0.016),
                              ivory, b=0.004)
                    for i in (1, 2, 4):
                        m.box((-0.015, -0.134 + i * 0.050, -0.065), (0.051, 0.023, 0.017),
                              brushed("37241c"), b=0.004)
                else:
                    for i in range(4):
                        ball(m, (0, -0.096 + i * 0.064, -0.054), 0.023,
                             ivory, n=12, flat=(1, 1, 0.73), crease=180)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, wheeze)
    rig.write()
    return m


def stitches(s):
    """Broad pairs of stitches spaced over the smooth knit."""
    x, y, z = s.p.T
    u = (x + 0.13 * y) / 0.092
    v = (0.72 * y - z) / 0.108
    x = np.abs((u + 0.5 * np.floor(v)) % 1 - 0.5)
    loop = np.exp(-((v % 1 - 0.30 - x) / 0.081)**2) * ease(0.34, 0.19, x)
    return shade(WOOL(s), -0.058 * loop)


def pod(b=BUILD):
    """The two halves meet under the chin and part over the crown."""
    m = Wear("hat", dict(main="acb541", trim="c3cb4a"), b, sheet=(512, 512))
    # Each arc travels from the forehead to the neck, closing at the cheek.
    rows = []
    t = np.linspace(0, 1, 27)
    split = np.sin(pi * np.clip(t / 0.602, 0, 1))**0.50
    # Sample the opening by angle around the face to carry the curve past the jaw.
    jaw = np.degrees(np.arcsin(np.sin(np.radians(53)) * np.sin(np.linspace(0, pi / 2, 10))))
    angles = [*jaw[1:], 59, 67, 75, 83, 90]
    for bdeg, lip, thick in [(0, -0.012, -0.090), (0, -0.020, -0.029), (0, -0.016, -0.006),
                             (0, 0, 0.007), (0, 0.019, -0.002), (0, 0.024, -0.018),
                             *((k, 0.024, -0.022) for k in angles)]:
        phi = np.radians(bdeg)
        cheek = np.sqrt(max(0, 1 - (np.sin(phi) / np.sin(np.radians(53)))**2)) / max(np.cos(phi), 0.01)
        upper = np.arccos(0.722 * cheek)
        lower = -pi - np.arccos(0.953 * cheek)
        a = upper + t * (lower - upper)
        gap = split**0.73 * (0.122 + 1.35 * lip)
        angle = np.radians(bdeg) + np.arcsin(gap / 0.333) * (1 - bdeg / 90)
        x = 0.330 * np.sin(angle)
        r = 0.339 - 0.039 * ease(-0.035, -0.230, np.cos(a) * 0.342)
        bulge = ease(49, -7, bdeg)
        tip = np.exp(-((t - 0.625) / 0.053)**2)
        brow = np.exp(-((t - 0.071) / 0.073)**2)
        r += bulge * (split * (0.116 + thick) + 0.089 * brow + 0.163 * tip)
        y = r * np.cos(angle) * np.cos(a)
        z = r * np.cos(angle) * np.sin(a)
        rows.append(np.column_stack((x, y, z)))
    rows = np.array(rows)
    with m.worn(), m.at(b.middle):
        for side in (-1, 1):
            half = rows * (side, 1, 1)
            m.grid(half[:6], BINDING, mat="trim", flip=side > 0, crease=180)
            m.grid(half[5:], stitches, flip=side > 0, crease=180)
            # Turn the exposed face edge in to meet the hair and chin.
            opening = np.concatenate([half[5:15, 0], half[13:4:-1, -1]])
            inner = opening * (0.289 / np.linalg.norm(opening, axis=1))[:, None]
            rim = [opening, 0.78 * opening + 0.22 * inner + Z * 0.021,
                   0.39 * opening + 0.61 * inner + Z * 0.019, inner]
            m.grid(rim, BINDING, mat="trim", flip=side > 0, crease=180)
        a = np.linspace(0.72, -1.73, 16)
        bed = []
        for x in (-0.162, 0, 0.162):
            radial = 0.329 - 0.90 * x*x + 0.052 * ease(-1.14, -1.73, a)
            bed.append(np.column_stack((np.full_like(a, x), radial * np.cos(a), radial * np.sin(a))))
        m.grid(bed, WOOL, flip=True, crease=180)
        ball(m, (0, -0.074, -0.408), 0.074, WOOL, n=10, flat=(1.10, 1.04, 0.78), crease=180)
        m.tube([(0, -0.075, -0.429), (0, -0.103, -0.482), (0.038, -0.119, -0.514),
                (0.064, -0.100, -0.485)], [0.029, 0.024, 0.020, 0.014], BINDING,
               n=8, mat="trim", crease=180)
    return m


def peas(b=BUILD):
    m = Wear("hair", dict(main="dfe570"), b)
    seats = {f"Pea {i + 1}": rot(a, X) @ Y for i, a in enumerate((27, -3, -33, -63))}

    def jiggle(t):
        pose = {}
        for i, (name, direction) in enumerate(seats.items()):
            phase = 2 * tau * t / 0.8 - i * 0.88
            hop = 0.018 * (0.5 + 0.5 * sin(phase))**3 - 0.004
            pose[name] = {"t": direction * hop}
        return pose

    with m.worn(), m.at(b.middle):
        for name, direction in seats.items():
            at = 0.359 * direction
            with m.joint(name, at):
                ball(m, at, 0.102, stitches, n=24, crease=180)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, jiggle)
    rig.write()
    return m


OUTFITS = {
    "chimney-sweep": (stovepipe, soot, fluebrush),
    "baby-kraken": (kraken, tentacles),
    "broom-valkyrie": (jellymould, besoms),
    "axolotl": (axolotl, gills, bib, newt),
    "accordion": (boater, accordion),
    "pea-pod": (pod, peas),
}

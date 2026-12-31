"""The washing line, hatching dragon, hearth rug, whale, big drum and knitted fish."""

from handpaint import V, X, Y, Z, ease, lay, noise, np, pi, rot, shade, sin, tau
from inn_motion import Rig, shut, thud
from inn_outfits import WOOL, knitted
from inn_outfits_three import snug
from inn_outfits_two import HORN, IRON, WOOD
from inn_player import BUILD
from inn_shapes import ball, limb
from inn_wear import Wear, brushed


ROPE = brushed("d7a264", 17)
BONE = brushed("f1d5ac", 14)


def _cord(x):
    """Shared sag and setback for the rope and the three pegs."""
    return x, 0.669 + 0.309 * x*x, x*0 - 0.247


def clothesline(b=BUILD):
    """Two poles splay just behind the ears. The cord hangs between the lashings."""
    m = Wear("hat", dict(main="ffffff"), b, sheet=(512, 512))
    with m.worn(), m.at(b.middle, rot(22, X)):
        for side in (-1, 1):
            foot = V(side * 0.209, -0.121, -0.146)
            with m.at(foot, rot(-7, X) @ rot(-side * 11.8, Z)):
                m.lathe([(0, 0), (0.032, 0), (0.038, 0.018), (0.035, 0.870),
                         (0.039, 0.896), (0.034, 0.906), (0, 0.906)], 18, WOOD, crease=74)
                for y in (0.281, 0.306, 0.813, 0.839, 0.865):
                    m.lathe([(0.032, y - 0.014), (0.047, y - 0.010), (0.049, y + 0.004),
                             (0.041, y + 0.014), (0.032, y + 0.014)], 16, ROPE, crease=138)
        x = np.linspace(-0.391, 0.391, 21)
        cord = np.column_stack(_cord(x))
        m.tube(cord, 0.014, ROPE, n=10, smooth=False, ends=(False, False))
    return m


def laundry(b=BUILD):
    """A shirt and two odd socks, each folded over the rope under a wooden peg."""
    m = Wear("hair", dict(main="ffffff"), b, sheet=(512, 512))
    red = brushed("bd5241", 5)
    names = ("Left sock", "Shirt", "Right sock")

    def swing(t):
        q = tau * t / 0.8 - pi / 2
        return {name: {"r": (9 * sin(q - i * 0.13), 0, 2 * sin(q + 0.2))}
                for i, name in enumerate(names)}

    with m.worn(), m.at(b.middle, rot(22, X)):
        for i, x in enumerate((-0.281, 0, 0.281)):
            with m.at(_cord(x), rot(5 - 5 * i, Z)), m.joint(names[i]):
                if i == 1:
                    m.pillow((0, -0.322, 0), (0.232, 0.324, 0.081), red, square=0.28,
                             puff=0.21, n=20, rows=8, crease=92)
                    for s in (-1, 1):
                        m.beam((s * 0.073, -0.037, 0), (s * 0.166, -0.150, 0),
                               0.099, 0.066, red, ref=Z, ease_by=0.016)
                else:
                    sock = BONE if i == 0 else brushed("607e9e", 47)
                    toe = 1 - i
                    m.tube([(0, -0.044, 0), (0, -0.142, 0), (toe * 0.005, -0.226, 0),
                            (toe * 0.049, -0.265, 0), (toe * 0.090, -0.278, 0)],
                           [0.059, 0.061, 0.062, 0.060, 0.054], sock, n=16, ref=Z, crease=180)
                for side in (-1, 1):
                    m.box((0, -0.081, side * 0.043), (0.059, 0.145, 0.042),
                          brushed("cb8542"), b=0.011, R=rot(-side * 8, X))
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, swing)
    rig.write()
    return m


def hatchling(b=BUILD):
    """A hollow, speckled shell with a broken edge framing the two bright eyes."""
    m = Wear("back", dict(main="ffffff"), b, sheet=(640, 640))
    leather = brushed("9f6035", 17)
    spots = [(0.15, 0.19, 0.036), (0.41, -0.22, 0.061), (0.29, 0.67, 0.046),
             (0.68, 0.39, 0.079), (0.93, 0.05, 0.035), (1.25, 0.72, 0.039)]

    def shell(s):
        u, v = s.a, s.y / 0.520
        mark = np.zeros(len(u))
        for x, y, r in spots:
            angle = (u + 0.26 * v) % (pi / 2)
            dist = (angle - x)**2 * 0.33**2 + (v - y)**2 * 0.52**2
            mark = np.maximum(mark, ease(r*r, 0.83 * r*r, dist))
        base = lay(s.fill("58877e"), "aeb186", ease(-0.18, 0.54, s.y))
        return shade(lay(base, "416d66", 0.68 * mark), 0.091 * noise(s.p, 63, 17, 2))

    def shape(a, r, y):
        x = r * np.sin(a)
        z = r * np.cos(a)
        # Two broken lines across the crown, joined at the narrow ends of the crack.
        lip = ease(0.247, 0.442, y)
        phase = a * 10 / pi
        jag = np.interp(phase, [0, 1, 3, 4, 5, 7, 8, 10, 11, 13, 15, 16, 18, 19, 20],
                        [0, 1, -0.6, 0.8, 0, 0.5, -0.5, 0.9, -0.7, 0.8, 0, -0.3, 0.4, -1, 0])
        x *= 1 + 0.54 * lip
        z *= 1 - 0.36 * lip
        z += lip * (0.035 * jag * r / 0.139 - 0.105)
        return x, y - 0.039 * lip, z

    def peek(t):
        blink = shut(t, 0.83, 1.19, 4.94, half=0.093)
        duck = thud(t, 2.01, 2.18)
        return {"Peek": {"s": (1, 1 - 0.65 * blink, 1 - 0.95 * blink),
                         "t": -Y * (0.070 * duck + 0.008 * blink)}}

    with m.worn():
        with m.at((0, 0.581, -0.568), rot(-14, X), (0.67, 0.61, 0.67)):
            arc = np.linspace(-pi / 2, 1.09, 15)
            body = [(0.358 * np.cos(t) * (1 - 0.12 * np.sin(t)), 0.52 * np.sin(t)) for t in arc]
            m.lathe([*body, (0.139, 0.465), (0.133, 0.433)], 40, shell, shape=shape, crease=95)
            m.lathe([(0.133, 0.433), (0, 0.433)], 40, brushed("352820"), shape=shape, crease=180)
            with m.joint("Peek", (0, 0.408, -0.105)):
                for side in (-1, 1):
                    ball(m, (side * 0.060, 0.408, -0.105), 0.042,
                         brushed("ffbd33"), n=12, flat=(1, 1, 1.20), crease=180)
            first = len(m.patches)
            m.lathe([(0, -0.545), (0.140, -0.517), (0.244, -0.453),
                     (0.322, -0.351), (0.366, -0.224), (0.383, -0.147),
                     (0.382, -0.103), (0.371, -0.091), (0.334, -0.099)],
                    40, leather, crease=116)
    # Pull the inside of the sling up against the waist in one continuous curve.
    for patch in m.patches[first:]:
        x, y, z = (patch.W + b.nodes["back"]).transpose(2, 0, 1)
        reach = ease(-0.606, -0.306, z) * ease(0.262, 0.496, y)
        patch.W[:, :, 2] += 0.191 * reach
        patch.W[:, :, 1] -= 0.039 * reach
    rig = Rig(m)
    rig.add("Look", 6.4, 40, peek)
    rig.write()
    return m


def hearthlid(b=BUILD):
    m = Wear("hat", dict(main="ffffff"), b)
    with m.worn(), m.at(b.middle, rot(2, X)):
        m.lathe([(0.165, 0.185), (0.260, 0.183), (0.286, 0.192), (0.289, 0.211),
                 (0.281, 0.224), (0.260, 0.227), (0.242, 0.260), (0.189, 0.305),
                 (0.121, 0.334), (0.066, 0.343), (0, 0.345)], 56, IRON, crease=105)
        a = np.linspace(-pi / 2, pi / 2, 18)
        m.tube(np.column_stack((0.073 * np.sin(a), 0.335 + 0.081 * np.cos(a), a * 0)),
               0.021, IRON, n=12, ref=Z, smooth=False, crease=180)
    return m


def ladles(b=BUILD):
    """Long wooden handles curve up into two shallow bowls."""
    m = Wear("hair", dict(main="ffffff"), b, sheet=(512, 512))
    horn = brushed("c88546", 16)

    def bowl(s):
        rim = ease(0.038, 0.052, s.y)
        return lay(horn(s), "eab371", rim)

    with m.worn(), m.at(b.middle, rot(22, X)):
        for side in (-1, 1):
            with m.at(R=rot(side * 90, Y)):
                m.tube([(0, 0.155, 0.201), (0, 0.237, 0.306), (0, 0.352, 0.373),
                        (0, 0.463, 0.387), (0, 0.574, 0.352)],
                       [0.048, 0.043, 0.038, 0.033, 0.027], horn, n=14, steps=4,
                       ref=X, ends=(False, False))
                with m.at((0, 0.596, 0.344), rot(-19, X)):
                    m.lathe([(0, -0.040), (0.050, -0.026), (0.079, 0.005),
                             (0.091, 0.043), (0.088, 0.053), (0.073, 0.051),
                             (0.061, 0.021), (0.035, 0.005), (0, 0.001)],
                            28, bowl, crease=122)
                m.lathe([(0.031, -0.027), (0.057, -0.025), (0.063, 0.011),
                         (0.055, 0.025), (0.032, 0.021)], 20, ROPE,
                        at=(0, 0.193, 0.258), R=rot(53, X), crease=140)
    return m


def hearthrug(b=BUILD):
    """A soft five-scallop cape with a deep fleece collar."""
    m = Wear("neck", dict(main="efd2a0"), b, sheet=(512, 512))

    def fleece(s):
        return shade(WOOL(s), 0.046 * noise(s.w, 42, 83, 2))

    def cape(a, r, y):
        x = r * np.sin(a)
        u = x / 0.213
        fall = ease(0.525, 0.277, y)
        wave = 1 - np.sqrt(0.51 + 0.48 * np.cos(5 * pi * u))
        hem = y + fall * (0.025 * wave + 0.034 * u**2)
        folds = sum(np.exp(-((u - k) / 0.109)**2) for k in (-0.51, 0, 0.51))
        back = ease(0, -0.46, np.cos(a)) * ease(0, 0.124, r)
        z = -0.206 - 0.102 * fall + r * np.cos(a) * 0.64 + 0.025 * u**2
        z += (0.020 * folds - 0.034 * (1 - u**2)) * back + 0.016 * fall * wave
        return x, hem, z

    def bounce(t):
        q = tau * t / 0.4
        return {"Cape": {"r": (3.4 * sin(q - 0.9), 0, 0), "t": Y * (0.008 * sin(q))}}

    with m.worn():
        with m.joint("Cape", (0, 0.536, -0.189)):
            m.lathe([(0, 0.247), (0.109, 0.242), (0.157, 0.247), (0.191, 0.266),
                     (0.208, 0.300), (0.213, 0.332), (0.195, 0.410), (0.173, 0.493),
                     (0.140, 0.544), (0.071, 0.558), (0, 0.558)],
                    80, fleece, shape=cape, crease=180)
        # The front vanishes under the chin. Most of the wool lies behind the neck.
        a = np.linspace(0, tau, 36, endpoint=False)
        back = ease(0.50, -1, np.cos(a))
        z = (0.171 + 0.065 * back) * np.cos(a)
        x = (0.145 + 0.019 * back) * np.sin(a)
        path = np.column_stack((x, 0.617 - 0.095 * back, z))
        first = len(m.patches)
        m.tube(path, 0.043 + 0.066 * back, fleece, n=14, ref=Y, smooth=False,
               closed=True, crease=180)
        for patch in m.patches[first:]:
            x, y, z = (patch.W + b.nodes["neck"]).transpose(2, 0, 1)
            patch.W[:, :, 0] *= 0.683 + 0.317 * ease(0.057, 0.209, -z) + 0.112 * ease(0.060, 0.155, z)
            patch.W[:, :, 1] -= 0.045 * ease(0.550, 0.635, y)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, bounce)
    rig.write()
    return m


def whale(b=BUILD):
    """A blue hood with a cream chin and a little jet of water."""
    m = Wear("hat", dict(main="ffffff"), b, sheet=(512, 512))

    def chin(s):
        rim = ease(0.161, 0.188, s.p[:, 1] + 0.135 * s.p[:, 2])
        return lay(brushed("4d5678", 37)(s), "f2d7b8", rim)

    with m.worn(), m.at(b.middle):
        snug(m, 0.334, chin, [(0.339, 1), (0.340, -1), (0.335, -3),
                              (0.325, -5), (0.291, -4)], brow=0.071)
        for side in (-1, 1):
            ball(m, (side * 0.205, 0.211, 0.161), 0.031, BONE, n=12,
                 R=rot(side * 46, Y) @ rot(33, X), flat=(1, 0.54, 1), crease=180)
        with m.at((0, 0.331, 0.119), rot(20, X)):
            jet = brushed("95bed2", 15)
            m.lathe([(0.026, -0.019), (0.033, 0.039), (0.067, 0.151), (0.077, 0.188),
                     (0.069, 0.227), (0.044, 0.254), (0, 0.265)], 22, jet, crease=180)
            for side in (-1, 1):
                m.tube([(0, 0.016, 0), (side * 0.038, 0.089, 0),
                        (side * 0.096, 0.128, 0), (side * 0.121, 0.123, 0)],
                       [0.023, 0.026, 0.041, 0.046], jet, n=10, ref=Z, steps=2,
                       ends=(False, True), crease=180)
    return m


def flukes(b=BUILD):
    """An off-centre tail rises up the back of the hood and flares over the crown."""
    m = Wear("hair", dict(main="ffffff"), b, sheet=(512, 512))
    blue = brushed("4d5678", 37)

    def sway(t):
        q = tau * t / 0.8
        return {"Tail": {"r": (0, 0, 2.7 * sin(q))},
                "Fluke": {"r": (5 * sin(q - 1.1), 0, -1.6 * sin(q))}}

    with m.worn(), m.at(b.middle, rot(22, X)), m.joint("Tail", (0, -0.247, -0.212)):
        m.tube([(0, -0.271, -0.194), (0.043, -0.157, -0.339), (0.167, 0.041, -0.397),
                (0.154, 0.247, -0.371), (0.086, 0.439, -0.347)],
               [0.109, 0.116, 0.108, 0.087, 0.085], blue, n=18, ref=X, crease=180)
        # One continuous fluke, with a dip where its two lobes meet.
        with m.at((0.086, 0.439, -0.350), rot(12, X)), m.joint("Fluke"):
            lobes = [(0, -0.114, 0.113, 0.091), (0.019, -0.111, 0.143, 0.094),
                     (0.043, -0.093, 0.181, 0.099), (0.078, -0.052, 0.212, 0.106),
                     (0.122, -0.015, 0.234, 0.106), (0.163, 0.013, 0.247, 0.101),
                     (0.201, 0.038, 0.255, 0.094), (0.239, 0.069, 0.268, 0.083),
                     (0.265, 0.099, 0.286, 0.072), (0.284, 0.135, 0.305, 0.057),
                     (0.296, 0.170, 0.313, 0.045), (0.304, 0.209, 0.308, 0.031),
                     (0.309, 0.252, 0.293, 0.016), (0.311, 0.273, 0.273, 0)]
            a = np.linspace(0, tau, 29)
            rows = []
            for i in range(1 - len(lobes), len(lobes)):
                x, lo, hi, depth = lobes[abs(i)]
                y = (lo + hi + (hi - lo) * np.cos(a)) / 2
                rows.append(np.column_stack((np.full_like(a, np.sign(i) * x), y, depth * np.sin(a))))

            def flash(s):
                x, y, z = s.p.T
                across, low, high, _ = np.asarray(lobes).T
                centre = np.interp(abs(x), across, (low + high) / 2)
                edge = 0.57 * (y - centre) - z
                return lay(blue(s), "efd5b5", ease(0.060, 0.070, edge))

            m.grid(rows, flash, crease=180)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, sway)
    rig.write()
    return m


def whalebelly(b=BUILD):
    m = Wear("outfit", dict(main="efd1ae"), b)
    with m.worn():
        ball(m, (0, 0.423, 0.164), 0.142, WOOL, flat=(0.99, 1.23, 0.44), n=28,
             R=rot(11, X), crease=180)
    return m


def shako(b=BUILD):
    """A small marching cap and one upright ivory plume."""
    m = Wear("hat", dict(main="40435b", trim="ffffff"), b, sheet=(512, 512))
    with m.worn(), m.at(b.middle - 0.021 * Z, rot(14, X)):
        m.lathe([(0.088, 0.247), (0.142, 0.248), (0.150, 0.259), (0.159, 0.400),
                 (0.153, 0.415), (0.129, 0.420), (0, 0.422)], 44, WOOL, crease=73)
        m.lathe([(0.144, 0.268), (0.157, 0.271), (0.160, 0.305), (0.151, 0.311)],
                40, HORN, mat="trim", crease=78)
        ball(m, (0, 0.341, 0.148), 0.043, HORN, n=16, flat=(1, 1, 0.55), mat="trim")
        with m.at((0, 0.360, 0.149), rot(8, X), (1, 1.10, 0.72)):
            def plume(a, r, y):
                edge = np.sin(a)
                nicks = sum(np.exp(-((y - h - 0.036 * abs(edge)) / 0.013)**2)
                            for h in (0.075, 0.162, 0.232))
                return r * (1 - 0.108 * nicks * edge**4), y

            arc = np.linspace(-1.26, pi / 2, 29)
            m.lathe([(0.072 * np.cos(t) * (1 + 0.23 * np.sin(t)),
                      0.174 + 0.179 * np.sin(t)) for t in arc],
                    24, BONE, shape=plume, mat="trim", crease=180)
    return m


def bassdrum(b=BUILD):
    """Two crossed drumsticks, thick rope lacing and one brass cymbal."""
    m = Wear("back", dict(main="ffffff"), b, sheet=(512, 512))
    crimson = brushed("bb473d", 22)

    with m.worn():
        m.pillow((0, 0.326, -0.297), (0.343, 0.264, 0.364), brushed("42445d", 24),
                 n=22, rows=8, square=0.70, puff=0.83, crease=180)
        first = len(m.patches)
        with m.at((0, 0.703, -0.464), rot(-46, X)):
            m.lathe([(0, -0.145), (0.276, -0.145), (0.279, 0.145), (0, 0.145)],
                    36, crimson, crease=52)
            for h in (-0.137, 0.140):
                m.lathe([(0.247, h - 0.019), (0.286, h - 0.019), (0.294, h - 0.008),
                         (0.294, h + 0.014), (0.282, h + 0.023), (0.245, h + 0.023)],
                        28, ROPE, crease=87)
            m.lathe([(0.263, 0.155), (0, 0.155)], 36, BONE)
            for side in (-1, 1):
                # One stick rests across the other, with its butt against the rim.
                tilt = 90 if side < 0 else 81
                with m.at((0, 0.198 + side * 0.020, 0), rot(side * 45, Y) @ rot(tilt, X)):
                    m.lathe([(0, -0.275), (0.019, -0.275), (0.026, -0.266), (0.021, 0.138),
                             (0.046, 0.159), (0.054, 0.191), (0.046, 0.218), (0.028, 0.236),
                             (0, 0.242)], 14, brushed("cf8846", 16), crease=118)
            angles = np.arange(16) * tau / 16
            line = [(0.293 * np.sin(a), (-1)**i * 0.122, 0.293 * np.cos(a))
                    for i, a in enumerate(angles)]
            m.tube(line, 0.014, ROPE, n=6, closed=True, ref=Z)
            for i in range(0, 16, 2):
                with m.at(line[i], rot(i * 22.5, Y)):
                    m.box((0, -0.022, 0), (0.052, 0.073, 0.045), HORN, b=0.010)
        with m.at((0, 0.988, -0.494), rot(5, X), (0.80, 1, 0.80)), m.joint("Cymbal"):
            m.lathe([(0, -0.095), (0.021, -0.095), (0.021, 0.082), (0.166, 0.056),
                     (0.181, 0.061), (0.179, 0.073), (0.085, 0.106), (0.028, 0.123),
                     (0.039, 0.148), (0.034, 0.175), (0, 0.184)], 24, HORN, crease=93)
    # Dish the hidden face of the barrel for the back of the tilted head.
    for patch in m.patches[first:]:
        x, y, z = (patch.W + b.nodes["back"]).transpose(2, 0, 1)
        limit = -0.441 + 1.17 * x*x + 1.03 * (y - 0.918)**2
        patch.W[:, :, 2] -= 0.026 * np.logaddexp(0, (z - limit) / 0.026)
    def shiver(t):
        q = tau * t / 0.4
        shake = 4.5 * sin(3 * q) * np.exp(-2 * (t % 0.4) / 0.4)
        return {"Cymbal": {"r": (shake, 0, -0.7 * shake)}}

    rig = Rig(m)
    rig.add("Stride", 0.8, 40, shiver)
    rig.write()
    return m


def herring(b=BUILD):
    """Rounded rows of pale yarn pick out the scales across a soft knitted fish."""
    m = Wear("hat", dict(main="ffffff"), b, sheet=(640, 640))

    def scales(s):
        u = np.arctan2(s.x, s.y) / 0.313
        v = np.arctan2(s.z, np.hypot(s.x, s.y) - 0.302) * 2.05
        arc = np.abs(v % 1 - 0.5)
        row = (u - 0.82 * np.sqrt(0.28 - arc*arc)) % 1
        edging = np.maximum(ease(0.702, 0.736, row) * ease(0.958, 0.914, row),
                            ease(1.59, 1.78, abs(v / 2.05)))
        tone = lay(s.fill("8799b9"), "f6d7a8", edging)
        yarn = np.abs((s.x / 0.039) % 1 - 0.5)
        return shade(tone, 0.082 * np.cos(tau * (s.z / 0.042 - yarn)) + 0.071 * noise(s.w, 88, 16))

    with m.worn(), m.at(b.middle, rot(7, X)):
        a = np.linspace(0, tau, 33)
        rows = []
        for t in np.linspace(-0.873, 1.258, 32):
            radial = V(np.sin(t), np.cos(t), 0)
            r = 0.153 * (1 - 0.608 * ease(0.378, 1.258, t))
            rows.append(0.319 * radial + r * (0.88 * np.outer(np.cos(a), radial)
                                             + 1.43 * np.outer(np.sin(a), Z)))
        for i in (0, -1):
            rows.insert(0 if i == 0 else len(rows), np.tile(rows[i].mean(axis=0), (len(a), 1)))
        m.grid(rows, scales, crease=180)
    return m


def fins(b=BUILD):
    """A button eye on each cheek, soft lips and a two-lobed tail."""
    m = Wear("hair", dict(main="8799b9", trim="ffffff"), b, sheet=(512, 512))

    def fork(m, at, axes):
        for side in (-1, 1):
            m.tube([at, at + V(0.044 * side, -0.038, -0.055),
                    at + V(0.081 * side, -0.083, -0.137 + side * 0.025)],
                   [0.059, 0.073, 0.031], knitted, n=10, ref=X, steps=3,
                   squash=0.64, ends=(False, True), crease=180)

    def flop(t):
        q = tau * t / 0.8
        return {"Tail 1": {"r": (2 * sin(q), 6 * sin(2 * q), 0)},
                "Tail 2": {"r": (5 * sin(q - 0.83), 10 * sin(2 * q - 0.89), 0)}}

    with m.worn(), m.at(b.middle, rot(7, X)):
        ball(m, (-0.255, 0.275, -0.014), 0.158, knitted, flat=(0.96, 1.09, 1.38), n=22, crease=180)
        for side in (-1, 1):
            with m.at((-0.328, 0.362, side * 0.158 - 0.014), rot(-side * 32, Y) @ rot(side * 55, X)):
                m.lathe([(0.055, -0.038), (0.056, 0.010), (0.041, 0.023), (0, 0.023)],
                        16, BONE, mat="trim", crease=150)
                ball(m, (0, 0.021, 0), 0.030, brushed("38231b"), mat="trim",
                     flat=(1, 0.58, 1), n=10, crease=180)
            ball(m, (-0.147, 0.258, side * 0.197), 0.083, knitted,
                 flat=(1.06, 0.84, 0.50), n=14, crease=180)
        line = [(0.282, 0.131, -0.031), (0.314, 0.082, -0.095), (0.320, 0.044, -0.161)]
        limb(m, "Tail", line, 2, lambda t: 0.061 - 0.013 * t, lambda t: 0.053 - 0.012 * t,
             knitted, n=10, rows=3, last=fork)
        # A high swept leading edge, tapering to a soft point at the back.
        with m.at((0, 0.413, 0), rot(-14, X)):
            m.tube([(-0.132, 0.002, 0), (-0.078, 0.067, 0), (0.007, 0.108, 0),
                    (0.091, 0.154, 0), (0.155, 0.219, 0)],
                   [0.040, 0.082, 0.091, 0.055, 0.013], knitted, n=14, steps=3,
                   squash=0.49, ref=Y, crease=180)
        for i in (0, 1):
            ball(m, (-0.403 + 0.017 * i, 0.237 - 0.035 * i, -0.014), 0.040, BONE, mat="trim",
                 flat=(1, 0.56, 2.32), R=rot(17, Z), n=12, crease=180)
    rig = Rig(m)
    rig.add("Stride", 0.8, 40, flop)
    rig.write()
    return m


OUTFITS = {
    "washing-line": (clothesline, laundry),
    "dragon-egg": (hatchling,),
    "hearth-rug-barbarian": (hearthlid, ladles, hearthrug),
    "whale": (whale, flukes, whalebelly),
    "big-drum": (shako, bassdrum),
    "fish": (herring, fins),
}

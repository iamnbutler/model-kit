"""Furniture for service. The cook works on +Z. The table has a place on either side."""

from cook_paint import cloth, enamel, iron
from handpaint import ease, lay, noise, np, ramp, rounded, shade, spin
from inn import model
from inn_bar import hasp, knee, scrubbed, worktop
from inn_finish import BEER, DARK, FORGE, MARINE, OAK, Piece, board, bronze, stud


def hide(s):
    grain = noise(s.w, 10, 1)
    a = s.n[:, 1] + 0.093 * grain
    c = ramp(
        a, (-0.8, "1c2c38"), (-0.21, "193c3d"), (0.13, "246359"), (0.7, "3e8872"), (0.91, "458873"), (1, "377963")
    )
    c = shade(c, 0.022 * noise(s.w, 64, 6))
    return lay(c, "b59562", 0.32 * ease(0.44, 0.0, abs(a - 0.81)) * ease(-0.1, 1.02, grain))


@model(
    "chair",
    "Tavern chair",
    "Furniture/Seating",
    "dining-chair",
    "wood leather brass",
    (28, 18),
    "A low-backed oak chair with a riveted bottle-green pad. The seat is 0.46 m high. "
    "Set a seated guest at the chair's floor pivot, facing +Z.",
)
def chair():
    m = Piece(384, ao=0.047, floor=True)
    # The boots swing behind the front edge of the pad. Keep the legs and apron tucked in.
    for side in (-1, 1):
        x = side * 0.158
        for z in (-0.168, 0.102):
            m.beam((x * 1.066, 0.01, z), (x, 0.39, z), 0.064, 0.061, board(OAK, "y", 2), 0.006)
            m.box((x * 1.066, 0, z), (0.077, 0.057, 0.074), board(DARK, "y", 4), 0.008)
            m.box((x * 1.052, 0.047, z), (0.07, 0.018, 0.068), bronze(4), 0.003)
        m.box((x, 0.293, -0.03), (0.052, 0.091, 0.299), board("7c3e25", "z", 3), 0.005)
        m.box((x, 0.119, -0.035), (0.04, 0.041, 0.298), board(OAK, "z", 4), 0.005)
        m.beam((x, 0.322, -0.18), (x, 0.488, -0.254), 0.066, 0.061, board(DARK, "y"))
        m.beam((x, 0.462, -0.247), (x, 0.892, -0.284), 0.058, 0.056, board(OAK, "y", 7), 0.007)
        m.slab((x, 0.853, -0.282), (0.069, 0.055, 0.067), board(BEER, "y"), r=0.008, b=0.006, seg=2)
        stud(m, (x, 0.9, -0.282), 0.024, R=spin())
    for z in (-0.171, 0.099):
        m.box((0, 0.302, z), (0.31, 0.073, 0.049), board("80452e"), 0.007)
    m.box((0, 0.124, -0.044), (0.327, 0.038, 0.041), board(DARK), 0.004)
    m.slab((0, 0.369, -0.035), (0.44, 0.039, 0.387), board(BEER), r=0.044, b=0.006)
    m.pillow((0, 0.396, -0.007), (0.448, 0.064, 0.413), hide, n=32, rows=10, square=0.29, puff=0.47, crease=74)
    for x in (-0.142, -0.05, 0.05, 0.142):
        stud(m, (x, 0.429, 0.198 - (0.006 if abs(x) > 0.1 else 0)), 0.0115)
    # A shallow arch above an open back. The seatward face clears quills and cloak folds.
    m.box((0, 0.535, -0.255), (0.329, 0.056, 0.045), board("7b4229"), 0.006)
    shape = [
        (-0.179, 0.051),
        (-0.121, 0.044),
        (0, 0.04),
        (0.121, 0.044),
        (0.179, 0.051),
        (0.179, -0.039),
        (0.11, -0.052),
        (0.063, -0.084),
        (0, -0.096),
        (-0.063, -0.084),
        (-0.11, -0.052),
        (-0.179, -0.039),
    ]
    with m.at((0, 0.831, -0.317), spin(0, 90)):
        m.prism(shape, [(0.005, 0), (0, 0.005), (0, 0.06), (0.005, 0.065)], board("a15b33", "x", 4, True))
    for x in (-0.037, 0.037):
        m.beam((x, 0.553, -0.255), (x * 0.51, 0.807, -0.28), 0.03, 0.035, board(BEER, "y", 2), 0.004)
    for a, z in ((0, -0.253), (180, -0.316)):
        with m.at((0, 0.849, z), spin(a)):
            m.box((0.0223, -0.0223, 0), (0.063, 0.063, 0.015), enamel(MARINE), 0.005, R=spin(0, 0, 45))
            stud(m, (0, 0, 0.006), 0.017)
    m.socket("seat", (0, 0.46, 0))
    return m


@model(
    "table",
    "Oak trestle table",
    "Furniture/Tables & desks",
    "dining-table trestle",
    "wood iron brass",
    (29, 22),
    "Two place settings on a straight-edged plank top at 0.75 m. Place the chair and guest "
    "at each floor socket. Use the plate and drink sockets on the same side for their order.",
)
def table():
    m = Piece(448, ao=0.106, floor=True)
    for j in range(4):
        m.box(
            (0, 0.671, (j - 1.5) * 0.25),
            (1, 0.079, 0.25),
            scrubbed((j + 2) % 4, [(0.352, 0.129, 0.109), (-0.349, -0.172, 0.105)]),
            0.006,
            density=1.45,
        )
    for side in (-1, 1):
        x = side * 0.355
        m.box((x, 0.621, 0), (0.119, 0.055, 0.889), board(DARK, "z"), 0.009)
        m.box((x, 0.05, 0), (0.127, 0.09, 0.798), board("955330", "z", 4, True), 0.011)
        m.box((x, 0.078, 0), (0.128, 0.536, 0.177), board("904e2f", "y", 7, True), 0.013)
        for s in (-1, 1):
            m.box((x, 0, s * 0.302), (0.146, 0.071, 0.151), board(DARK, "z"), 0.01)
            m.box((x, 0.061, s * 0.339), (0.131, 0.083, 0.056), iron(FORGE), 0.005)
            with m.at((x, 0, 0), spin(0 if s > 0 else 180)):
                knee(m, 0, 0.63, 0.067, 0.092, 0.281, 0.269, 8)
        with m.at((x, 0, 0), spin(90 * side)):
            m.box((0, 0.199, 0.075), (0.094, 0.112, 0.104), board(DARK, "z"), 0.007)
            m.box((0, 0.152, 0.091), (0.055, 0.225, 0.032), board(BEER, "y"), 0.006, R=spin(0, -4))
            for y in (0.11, 0.55):
                stud(m, (0, y, 0.064), 0.021)
        m.box((x, 0.565, 0), (0.135, 0.036, 0.181), bronze(2), 0.005)
    m.box((0, 0.195, 0), (0.805, 0.124, 0.096), board("6b3925", "x", 3, True), 0.008)
    m.socket("top", (0, 0.75, 0))
    for suffix, side in (("front", 1), ("back", -1)):
        m.socket("chair-" + suffix, (0, 0, 0.8 * side), 180 if side == 1 else 0)
        m.socket("plate-" + suffix, (-0.05 * side, 0.75, 0.27 * side), 0 if side == 1 else 180)
        m.socket("drink-" + suffix, (0.36 * side, 0.75, 0.12 * side), 0 if side == 1 else 180)
    return m


def legs(m, height):
    for side in (-1, 1):
        x = side * 0.406
        for end in (-1, 1):
            z = end * 0.396
            m.box((x, 0, z), (0.123, height, 0.125), board("874226", "y", side + end + 4, True), 0.011)
            m.box((x, 0.009, z), (0.14, 0.084, 0.141), board(DARK, "y", 3), 0.009)
            m.box((x, 0.08, z), (0.143, 0.034, 0.146), iron(FORGE), 0.005)
            stud(m, (x, 0.097, 0.467 * end), 0.019, R=spin(0, 90 * end))
        m.box((x, height - 0.14, 0), (0.108, 0.134, 0.741), board(OAK, "z", 5), 0.01)
    for z in (-0.381, 0.381):
        m.box((0, height - 0.132, z), (0.721, 0.127, 0.103), board(OAK, "x", 8, True), 0.007)


def lower_shelf(m, level):
    for i in range(4):
        m.box((0, level - 0.055, (i - 1.5) * 0.19), (0.794, 0.055, 0.19), board(OAK, "x", i + 8, True), 0.006)
    for side in (-1, 1):
        m.box((side * 0.39, level - 0.077, 0), (0.092, 0.074, 0.73), board(DARK, "z"), 0.005)
    m.socket("shelf", (0, level, 0))


def chopping_surface(state):
    base = board("d9a15c", "x", seed=12, knot=True)
    rng = np.random.default_rng(419)
    scores = rng.uniform([-0.185, -0.045, -0.6, 0.05], [0.187, 0.061, 0.7, 0.18], (25, 4))

    def chop(s):
        x, z = s.x, s.z
        c = base(s)
        n = noise(s.p, 24, 7)
        scratch = np.zeros_like(x)
        for u, v, a, l in scores:
            d = abs(x - u + a * (z - v))
            scratch = np.maximum(scratch, ease(0.004, 0.0006, d) * ease(l, l * 0.75, abs(z - v)))
        c = lay(c, "874622", 0.41 * scratch * (s.n[:, 1] > 0.86))
        for a in (-0.348, 0.348):
            c = lay(c, "793e22", ease(0.003, 0.001, abs(x - a)))
        if state == "floured":
            # A hand swept the middle clear. The pestle left a circular mark in the dust.
            w = noise(s.p, 6, 4)
            field = np.hypot(x + 0.091, z * 1.3) + 0.09 * w + 0.045 * n
            dust = 0.87 * ease(0.39, 0.24, field)
            dust *= ease(0.052, 0.078, abs(z - 0.4 * x**2 + 0.084) + 0.008 * n)
            dust *= ease(0.011, 0.019, abs(np.hypot(x + 0.224, z - 0.052) - 0.108) + 0.003 * n)
            c = lay(c, "fff0cf", (dust + 0.42 * ease(0.7, 1.2, n)) * ease(0.56, 0.86, s.n[:, 1]))
        return c

    return chop


@model(
    "prep",
    "Inn chopping block",
    "Kitchen/Counters & stations",
    "chopping-block workbench",
    "wood iron brass",
    (26, 26),
    "Freestanding prep station with a heavy end-capped block and a tool shelf. "
    "The working spot on the board matches the cooking game's prep counter. Leave room in front at +Z.",
    states={
        "clean": "Scrubbed clean, though the knife marks have gone deep.",
        "floured": "A sweep of flour from the last batch of rolls.",
    },
)
def prep(state):
    m = Piece(512, ao=0.09, floor=True)
    legs(m, 0.791)
    lower_shelf(m, 0.184)
    for i in range(5):
        m.box(
            (0, 0.769, (i - 2) * 0.2),
            (0.98, 0.131, 0.2),
            board(("a76635", "b6753e", "ad6937")[i % 3], "x", i + 7, True),
            0.006,
        )
    m.slab(
        (0, 0.895, 0.254), (0.892, 0.037, 0.477), chopping_surface(state), r=0.046, b=0.007, seg=4, density=2.15
    )
    for side in (-1, 1):
        with m.at(R=spin(90 * side)):
            m.beam(
                (-0.286, 0.174, 0.404), (0.286, 0.666, 0.404), 0.084, 0.072, board("824225", "y", 7, True), 0.008
            )
            for z in (-0.33, 0.315):
                m.box((z, 0.773, 0.486), (0.063, 0.124, 0.017), iron(FORGE), 0.006)
                stud(m, (z, 0.837, 0.492), 0.013)
    m.box((0, 0.642, 0.405), (0.666, 0.118, 0.069), enamel(MARINE, seed=2), 0.006)
    hasp(m, 0, 0.727, 0.438, 0.164)
    for x in (-0.408, 0.408):
        stud(m, (x, 0.691, 0.457), 0.017)
    m.socket("top", (0, 0.932, 0.28))
    for i, x in enumerate((-0.294, 0, 0.294)):
        m.socket(f"ingredient-{i + 1}", (x, 0.9, -0.246))
    return m


def track(u):
    """Height, depth and pitch of a shutter slat on its curved oak runner."""
    radius = 0.079
    t = min(max(0, (u - 0.701) / radius), np.pi / 2)
    return (
        min(u, 0.701) + radius * np.sin(t),
        0.382 - radius * (1 - np.cos(t)) - max(0, u - 0.701 - radius * np.pi / 2),
        -np.degrees(t),
    )


def shutter(m):
    targets = {"Open": {}, "Close": {}}
    for i in range(14):
        key = f"Slat {i + 1}"
        h = 0.157 + i * 0.046
        # The straight, unrolled shutter is the bind pose. Both clips key every slat.
        with m.joint(key, (0, h, 0.382)):
            tone = ("21615b", "276259", "2e6f62", "2f7167")[i % 4]
            m.box((0, h - 0.023, 0.382), (0.735, 0.046, 0.020), enamel(tone, seed=i, brush="x"), 0.005)
            if i == 0:
                m.box((0, h - 0.017, 0.394), (0.732, 0.034, 0.015), board("ae6933"), 0.004)
                for x in (-0.095, 0.095):
                    m.box((x, h - 0.013, 0.416), (0.03, 0.026, 0.045), iron(FORGE), 0.004)
                m.box((0, h - 0.013, 0.437), (0.247, 0.026, 0.031), bronze(2), 0.007)
        for clip, data in targets.items():
            rot, xyz = [], []
            for v in np.linspace(0, 1, 41):
                q = ease(0, 1, v)
                y, z, rx = track(h + 0.545 * (q if clip == "Open" else 1 - q))
                xyz.append((0.8 * v, 0, y - h, z - 0.382))
                rot.append((0.8 * v, 0, rx, 0))
            data[key] = {"rotation": rot, "translation": xyz}
    for label, tr in targets.items():
        m.clip(label, tr)


@model(
    "pantry",
    "Roll-front larder",
    "Kitchen/Counters & stations",
    "cupboard larder",
    "wood iron brass",
    (26, 19),
    "Store ingredients behind a tambour door that rolls under the worktop. "
    "The two shelf heights match the cooking set. Leave the front clear at +Z. "
    "Play either clip once and hold its last pose.",
    states={
        "open": "Two oak shelves. Pull down the slats with Close.",
        "shut": "The door is down. Play Open to roll it back up.",
    },
)
def pantry(state):
    m = Piece(512, ao=0.072, floor=True)
    worktop(m)
    for j in range(7):
        m.box(((j - 3) * 0.119, 0.068, -0.398), (0.119, 0.72, 0.059), board("7c422b", "y", j, True), 0.005)
    for side in (-1, 1):
        with m.at(R=spin(90 * side)):
            for i, x in enumerate((-0.221, 0, 0.221)):
                m.box((x, 0.073, 0.405), (0.221, 0.684, 0.051), board("995434", "y", 3 + i), 0.005)
            for y in (0.061, 0.656):
                m.box((0, y, 0.416), (0.764, 0.114, 0.066), board("6c3321"), 0.007)
            m.beam((-0.314, 0.161, 0.412), (0.316, 0.684, 0.412), 0.085, 0.066, board("a56137", "y", 6))
        for end in (-1, 1):
            m.box((side * 0.421, 0, end * 0.395), (0.101, 0.784, 0.115), board(OAK, "y", 5, True), 0.01)
            m.box((side * 0.421, 0.036, end * 0.395), (0.116, 0.073, 0.134), iron(FORGE), 0.009)
        m.box((side * 0.385, 0.104, 0.432), (0.051, 0.656, 0.062), board(DARK, "y"), 0.005)
        for y in (0.138, 0.674):
            stud(m, (side * 0.426, y, 0.45), 0.019)
    m.box((0, 0.063, 0), (0.795, 0.073, 0.721), board("ac6336"), 0.007)
    m.box((0, 0.043, 0.403), (0.788, 0.09, 0.079), board("874729", "x", 7, True), 0.007)
    m.box((0, 0.422, 0), (0.786, 0.054, 0.724), board("b87842", "x", 5, True), 0.006)
    m.box((0, 0.719, 0.444), (0.792, 0.067, 0.045), board("8a502f"), 0.005)
    m.box((0, 0.739, 0.468), (0.764, 0.019, 0.013), bronze(1), 0.003)
    shutter(m)
    m.pose("Close" if state == "open" else "Open")
    m.socket("shelf", (0, 0.476, 0))
    m.socket("floor-shelf", (0, 0.136, 0))
    return m


def cistern(m):
    """Open copper bowl, rolled rim and riveted drain, all visible from below."""

    def finish(s):
        c = bronze(3, copper=True)(s)
        v = noise(s.w, (17, 10, 17), 1)
        c = shade(c, 0.085 * v)
        c = lay(c, "693532", 0.72 * ease(0.67, 0.58, s.y))
        c = lay(c, "764035", 0.42 * ease(0.008, 0.001, abs(s.y - 0.802 + 0.001 * v)))
        return lay(c, "ffca82", 0.38 * ease(0.729, 0.86, s.y))

    shell = rounded(0.956, 0.741, 0.132, 6)

    def rim(inset):
        return rounded(0.956 - 2 * inset, 0.741 - 2 * inset, max(0.019, 0.132 - inset), 6)

    with m.at((0, 0, 0.06)):
        m.prism(
            shell,
            [
                (rim(0.104), 0.558),
                (rim(0.076), 0.571),
                (rim(0.052), 0.609),
                (rim(0.029), 0.817),
                (rim(0.003), 0.824),
                (rim(0), 0.839),
                (rim(0.003), 0.854),
                (rim(0.017), 0.862),
                (rim(0.032), 0.86),
                (rim(0.047), 0.844),
                (rim(0.054), 0.816),
                (rim(0.082), 0.623),
                (rim(0.102), 0.585),
            ],
            finish,
            crease=62,
        )
        m.lathe(
            [(0, 0.582), (0.054, 0.582), (0.052, 0.589), (0.036, 0.588), (0.03, 0.586), (0, 0.586)],
            18,
            lambda s: lay(bronze(4)(s), "382633", ease(0.033, 0.028, s.r)),
            at=(0, 0, -0.139),
        )
    m.socket("top", (0, 0.8, 0.06))
    m.socket("basin", (0, 0.585, 0.06))


def lift_pump(m):
    teal = enamel("20504c", seed=4, under="b06438", worn=0.88)
    with m.at((0, 0, -0.396)):
        m.lathe(
            [
                (0, 0.805),
                (0.095, 0.805),
                (0.095, 0.845),
                (0.082, 0.857),
                (0.068, 0.864),
                (0.061, 1.007),
                (0.072, 1.049),
                (0.072, 1.132),
                (0.075, 1.168),
                (0, 1.168),
            ],
            24,
            teal,
        )
        for h, r in ((0.857, 0.08), (1.04, 0.076), (1.144, 0.081)):
            m.lathe([(0, h), (r, h), (r, h + 0.013), (r - 0.003, h + 0.017), (0, h + 0.017)], 20, bronze(2))
        m.tube(
            [(0, 1.069, 0.046), (0, 1.096, 0.164), (0, 1.076, 0.253), (0, 1.002, 0.286)],
            [0.046, 0.035, 0.034, 0.031],
            teal,
            n=16,
            steps=4,
            ends=(False, False),
        )
        m.lathe(
            [(0, 0.987), (0.032, 0.987), (0.04, 0.993), (0.041, 1.022), (0.033, 1.031), (0, 1.031)],
            16,
            lambda s: lay(bronze(3)(s), "382338", ease(0.028, 0.022, s.r)),
            at=(0, 0, 0.282),
        )
        m.socket("spout", (0, 0.988, 0.282))
        m.box((-0.101, 1.109, 0), (0.072, 0.125, 0.046), iron(FORGE), 0.011)
        m.lathe(
            [(0, -0.061), (0.027, -0.061), (0.027, 0.063), (0, 0.067)],
            14,
            bronze(2),
            at=(-0.101, 1.202, 0),
            R=spin(0, 90),
        )
        with m.joint("Lever", (-0.101, 1.202, 0)):
            m.beam((-0.056, 1.206, 0.046), (-0.353, 1.27, 0.046), 0.038, 0.038, iron("413544"), 0.005)
            m.tube([(-0.26, 1.25, 0.046), (-0.39, 1.279, 0.046)], 0.039, board("a44727", "x", 3), 14)
            stud(m, (-0.101, 1.202, 0.065), 0.023)
            m.socket("handle", (-0.337, 1.267, 0.046))
    m.clip(
        "Pump",
        {
            "Lever": {
                "rotation": [
                    (t, 0, 0, d)
                    for t, d in (
                        (0, 0),
                        (0.08, 4),
                        (0.21, 20),
                        (0.34, 37),
                        (0.42, 42),
                        (0.5, 38),
                        (0.66, 15),
                        (0.78, 3),
                        (0.85, 0),
                    )
                ]
            }
        },
    )


def tea_towel(m):
    for x in (-0.274, 0.274):
        m.box((x, 0.474, 0.451), (0.034, 0.042, 0.052), bronze(3), 0.006)
    m.tube([(-0.295, 0.503, 0.47), (0.295, 0.503, 0.47)], 0.014, iron("393445"), 14)
    strip = [
        (0.306, 0.449),
        (0.42, 0.449),
        (0.505, 0.45),
        (0.522, 0.46),
        (0.523, 0.479),
        (0.506, 0.489),
        (0.47, 0.49),
        (0.351, 0.479),
        (0.219, 0.485),
    ]
    sheet = np.array(
        [
            [
                (
                    x + 0.08,
                    y + 0.012 * np.sin(x * 19) * ease(0.32, 0.21, y),
                    z + 0.005 * np.cos(x * 73) * ease(0.48, 0.32, y),
                )
                for x in np.linspace(-0.149, 0.149, 13)
            ]
            for y, z in strip
        ]
    )

    def linen(s):
        c = cloth("fae9c5", "b14430", check=0.052, weave=1.6)(s)
        return lay(c, "862527", ease(0.009, 0.003, abs(s.y - 0.249 + 0.01 * np.cos(s.x * 21))))

    m.sheet_of(sheet, linen, thick=0.005)


def surface(m, state):
    if state == "empty":
        return

    def water(s):
        ripple = np.hypot(s.x, s.z + 0.115)
        n = noise(s.w, 6, 4)
        foam = abs(np.sin(ripple * 43 + 0.33 * n))
        c = shade(s.fill("93805b" if state == "dirty" else "498997"), 0.13 * n)
        c = lay(c, "bfe1d7", 0.56 * ease(0.189, 0.01, foam) * ease(0.267, 0.081, ripple))
        return lay(c, "ffe1a8" if state == "dirty" else "add7cb", 0.57 * ease(0.18, 0.013, abs(n - 0.182)))

    m.flat(rounded(0.85, 0.636, 0.094, 6) + (0, 0.06), 0.8, water)
    if state == "full":
        return

    def soap(s):
        t = s.n[:, 1] + 0.17 * noise(s.w, 18, 4)
        if state == "dirty":
            return ramp(t, (-1, "86775c"), (0.5, "d4b67c"), (1, "fce8bc"))
        return ramp(t, (-1, "43738d"), (0.32, "9ecdcf"), (0.7, "e1f2eb"), (1, "fff9ea"))

    points = [
        (-0.31, 0.198, 0.075),
        (-0.21, 0.253, 0.067),
        (-0.282, 0.129, 0.061),
        (0.281, 0.229, 0.098),
        (0.225, 0.292, 0.061),
        (0.164, 0.219, 0.046),
        (0.323, 0.141, 0.049),
    ]
    if state == "suds":
        points += [
            (-0.176, -0.108, 0.122),
            (-0.307, -0.063, 0.072),
            (-0.091, 0.081, 0.1),
            (0.018, -0.093, 0.086),
            (0.17, -0.136, 0.079),
            (0.08, 0.091, 0.112),
            (-0.062, 0.22, 0.086),
            (-0.216, 0.062, 0.079),
            (0.07, 0.232, 0.054),
            (-0.264, 0.292, 0.035),
            (-0.068, 0.327, 0.028),
            (0.258, -0.153, 0.045),
            (0.299, -0.088, 0.033),
            (0.275, 0.036, 0.042),
            (-0.355, -0.154, 0.029),
        ]
    for i, (x, z, r) in enumerate(points):
        d = 2 * r if state == "suds" else 1.35 * r
        m.pillow((x, 0.799 - d * 0.36, z), (d, d * 0.86, d), soap, n=12, rows=6, square=1, puff=1, crease=76)
    if state == "dirty":
        from inn_stoneware import trencher_paint

        for x in (-0.115, 0.133):
            m.lathe(
                [
                    (0, 0),
                    (0.159, 0),
                    (0.19, 0.014),
                    (0.26, 0.045),
                    (0.27, 0.057),
                    (0.263, 0.065),
                    (0.211, 0.03),
                    (0.184, 0.022),
                    (0, 0.022),
                ],
                32,
                trencher_paint(True),
                at=(x, 0.7735, 0.079),
                R=spin(90, 55),
            )


@model(
    "wash",
    "Hand-pump washstand",
    "Kitchen/Washing up",
    "sink pump",
    "copper iron wood",
    (28, 29),
    "A copper tub sunk into an oak stand. Work from +Z. The water line and basin match "
    "the cooking set sink. The Pump clip drives the handle. Attach flowing water at the spout socket.",
    states={
        "empty": "An empty hammered basin under the hand pump.",
        "full": "A fresh fill with ripples under the spout.",
        "suds": "Warm water heaped with foam.",
        "dirty": "Two sauce-streaked plates in yesterday's water.",
    },
)
def wash(state):
    m = Piece(512, ao=0.076, floor=True)
    legs(m, 0.586)
    lower_shelf(m, 0.163)
    m.box((0, 0.536, 0.059), (1, 0.022, 0.845), board("7b452c"), 0.01)
    m.box((0, 0.556, -0.405), (1, 0.269, 0.19), board("844b35", "x", 9, True), 0.009)
    for side in (-1, 1):
        m.box((0.455 * side, 0.552, 0.06), (0.089, 0.208, 0.756), board("9e5833", "z", 1), 0.009)
    for y in (0.557, 0.686):
        m.box((0, y, 0.454), (0.989, 0.129, 0.061), board("a66436", "x", 2, True), 0.007)
        for x in (-0.435, 0.435):
            stud(m, (x, y + 0.055, 0.483), 0.02)
    cistern(m)
    lift_pump(m)
    tea_towel(m)
    surface(m, state)
    return m

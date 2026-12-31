"""A stone range with a real recess and a removable fire. Lamps and fire use emissive texels."""

import itertools

from cook_paint import iron
from handpaint import cos, ease, lay, noise, np, pi, ramp, sin, spin, wave
from inn import model
from inn_finish import Piece, bronze, stone, stud


def firebrick(seed, hot):
    base = stone(seed, ("85482d", "a4522d", "95412c", "ae6344", "87432f")[seed % 5])

    def paint(s):
        c = base(s)
        x, y, z = s.w.T
        radius = np.hypot(x, np.maximum(y - 0.323, 0))
        soot = ease(0.6, 0.26, radius + 0.016 * noise(s.w, 12, seed))
        c = lay(c, "251b1a", 0.8 * soot)
        if hot:
            c = lay(c, "ff7424", 0.92 * ease(0.33, 0.263, radius) * ease(0.47, 0.31, z))
        return c

    return paint


def flame(m, name, at, height, bend, seed, n=10):
    """A curved flame, narrow where it meets the fuel, yellow at its heart."""

    def flick(a, r, y):
        u = y / height
        return (
            np.sin(a) * r + bend * (u**2 - 0.19 * np.sin(u * 6)),
            y,
            0.82 * np.cos(a) * r + 0.09 * height * np.sin(7 * u),
        )

    def paint(s):
        return ramp(
            s.y / height + 0.041 * noise(s.p, 35, seed),
            (0, "fc6211"),
            (0.22, "fff185"),
            (0.43, "ffcc44"),
            (0.75, "ff7b12"),
            (1, "ec4310"),
        )

    with m.joint(name, at):
        m.lathe(
            [
                (a * height, b * height)
                for a, b in (
                    (0, 0),
                    (0.14, 0.054),
                    (0.199, 0.24),
                    (0.169, 0.5),
                    (0.094, 0.72),
                    (0.044, 0.88),
                    (0, 1),
                )
            ],
            n,
            paint,
            at=at,
            mat="glow",
            shape=flick,
            crease=80,
        )
    amplitude = (0, 0.1, -0.05, 0.125, -0.015, -0.108, 0.055, -0.08, 0.01, 0.073, -0.034, 0.096, 0)
    f = np.roll(amplitude[:-1], seed)
    return {
        "scale": [(i * 0.1, 1 - v * 0.46, 1 + v, 1 - v * 0.39) for i, v in enumerate([*f, f[0]])],
        "rotation": wave(1.2, 12, 0, 3.4, 5, phase=seed * 0.2, cycles=2),
    }


def embers(s):
    crack = noise(s.w, (3, 15, 14), 2)
    return ramp(crack, (-1, "2e1d26"), (0.2, "67211a"), (0.45, "d5370e"), (1.3, "ffae29"))


@model(
    "hearth",
    "Hob over an open fire",
    "Kitchen/Counters & stations",
    "hearth stove hob",
    "brick iron brass",
    (28, 19),
    "A one-tile range with a brick arch, ash pan and black iron hob. "
    "Place a pan at the top socket, 0.925 m. The open side faces the cook at +Z.",
    states={
        "lit": "Logs smoulder behind a fire guard. Play Flicker to stir the flames.",
        "cold": "The same stove banked for the night, with blackened wood on its grate.",
    },
)
def hearth(state):
    m = Piece(512, ao=0.115, floor=True)
    lit = state == "lit"
    dark = iron("342d32", lit="867363")
    # A recessed firebox and dressed ashlar plinth.
    m.box((0, 0, 0), (0.972, 0.16, 0.954), stone(3, "68574a"), 0.018)
    m.box((0, 0.153, -0.194), (0.941, 0.655, 0.547), stone(6, "625b60"), 0.01)
    # Bonded stone closes the back, so this can also stand in the room.
    for j in range(5):
        ends = (-0.31, 0.048, 0.31) if j % 2 else (-0.31, -0.113, 0.162, 0.31)
        for a, b in itertools.pairwise(ends):
            m.box(
                ((a + b) / 2, 0.153 + j * 0.128, -0.469),
                (b - a, 0.128, 0.048),
                stone(j, ("766761", "8a7566", "6e6060")[j % 3]),
                0.008,
            )
    m.box((0, 0.15, 0.178), (0.569, 0.455, 0.088), iron("392123"), 0.009)
    for side in (-1, 1):
        for j in range(5):
            y = 0.153 + j * 0.128
            for i in range(3 if j % 2 else 2):
                ends = [-0.47, -0.268, 0.103, 0.415] if j % 2 else [-0.47, -0.039, 0.415]
                a, b = ends[i : i + 2]
                m.box(
                    (0.384 * side, y, (a + b) / 2),
                    (0.201, 0.128, b - a),
                    stone(j + i, ("817269", "6e6060", "8c8175")[j % 3]),
                    0.011,
                )
        m.box((side * 0.37, 0.155, 0.284), (0.213, 0.173, 0.39), firebrick(1, lit), 0.012)
        m.box((side * 0.372, 0.327, 0.296), (0.216, 0.453, 0.282), firebrick(2, lit), 0.008)
        for i in range(3):
            m.box((side * 0.437, 0.328 + i * 0.15, 0.439), (0.083, 0.15, 0.073), firebrick(i + 1, lit), 0.007)
    # Separate voussoirs follow the curve. The keystone stands proud.
    for i in range(9):
        a, b = i * pi / 9, (i + 1) * pi / 9
        r = 0.434 if i == 4 else 0.416
        outline = [(rad * cos(t), -rad * sin(t)) for rad, t in ((0.263, a), (r, a), (r, b), (0.263, b))]
        depth = 0.309 if i == 4 else 0.296
        with m.at((0, 0.327, 0.186), spin(0, 90)):
            m.prism(
                outline,
                [(0.007, 0), (0, 0.007), (0, depth - 0.009), (0.008, depth)],
                firebrick(i + 2, lit),
                density=1.12,
            )
    m.box((0, 0.583, 0.171), (0.906, 0.204, 0.548), firebrick(3, lit), 0.01)
    m.box((0, 0.613, -0.009), (0.534, 0.155, 0.847), dark, 0.012)
    # Ash drawer and a bowed grate with brass studs.
    m.box((0, 0.02, 0.471), (0.49, 0.118, 0.038), dark, 0.012, mat="matt")
    m.box((0, 0.063, 0.483), (0.18, 0.034, 0.034), bronze(2), 0.009, mat="matt")
    for side in (-1, 1):
        stud(m, (side * 0.194, 0.081, 0.49), 0.015)
    m.box((0, 0.149, 0.32), (0.55, 0.045, 0.31), dark, 0.008, mat="matt")
    for i in range(-3, 4):
        m.box((0.082 * i, 0.177, 0.434), (0.022, 0.141, 0.037), iron(), 0.004, mat="matt")
    m.box((0, 0.294, 0.448), (0.54, 0.035, 0.034), dark, 0.006, mat="matt")
    for i in (-1, 0, 1):
        y, z = ((0.238, 0.365), (0.233, 0.262), (0.285, 0.308))[i + 1]
        m.tube(
            [(-0.194, y + 0.018 * i, z), (0.194, y - 0.018 * i, z + 0.004)],
            0.048,
            embers if lit else iron("4c3531"),
            12,
            mat="glow" if lit else "matt",
        )
    if lit:
        tracks = {}
        for i, (x, y, z, h, b) in enumerate(
            (
                (-0.155, 0.261, 0.32, 0.188, -0.027),
                (-0.059, 0.307, 0.29, 0.235, 0.038),
                (0.057, 0.302, 0.315, 0.193, 0.039),
                (0.15, 0.252, 0.347, 0.175, -0.022),
                (-0.033, 0.26, 0.367, 0.147, 0.044),
            )
        ):
            name = f"Flame {i + 1}"
            tracks[name] = flame(m, name, (x, y, z), h, b, i)
        m.clip("Flicker", tracks)
        m.socket("light", (0, 0.411, 0.431))
    m.box((0, 0.767, 0), (1, 0.104, 1), dark, 0.019, mat="matt")
    for j in (-1, 1):
        for k in (-1, 1):
            stud(m, (j * 0.428, 0.871, k * 0.426), 0.022, R=spin())
    m.lathe(
        [
            (0, 0.86),
            (0.384, 0.86),
            (0.379, 0.887),
            (0.363, 0.893),
            (0.327, 0.894),
            (0.312, 0.891),
            (0.285, 0.888),
            (0, 0.888),
        ],
        40,
        dark,
        mat="matt",
    )
    m.lathe(
        [(0.315, 0.879), (0.315, 0.897), (0.29, 0.897), (0.29, 0.879), (0.315, 0.879)],
        40,
        bronze(2, True),
        mat="matt",
    )
    for i in range(6):
        with m.at(R=spin(i * 60)):
            m.box((0, 0.884, 0.213), (0.05, 0.041, 0.324), iron(), 0.007, mat="matt")
    m.socket("top", (0, 0.925, 0))
    return m


def helmet(s):
    # A blackened bowl with cool vertical hammer marks. Follow the steel between the seams.
    a = s.a
    n = noise(s.w, (18, 7, 18), 2)
    value = s.n[:, 1] + 0.054 * n + 0.064 * np.cos(6 * a + 0.48)
    c = ramp(value, (-0.5, "292332"), (0, "393442"), (0.18, "494251"), (0.65, "696676"), (1, "9e9295"))
    line = np.abs(np.sin(a * 4))
    c = lay(c, "282539", 0.92 * ease(0.097, 0.049, line))
    c = lay(c, "d7cbac", 0.35 * ease(0.061, 0, abs(line - 0.159)))
    return lay(c, "ebac63", ease(0.087, 0.018, s.r) * 0.44)


def tallow(s):
    h = s.w[:, 1] - 0.009 * noise(s.p, 23, 1)
    return ramp(
        h + s.n[:, 1] * 0.026,
        (0.056, "a05b32"),
        (0.135, "dfa14a"),
        (0.233, "ffe4a3"),
        (0.293, "fff0bc"),
        (0.324, "f8bd57"),
    )


@model(
    "helm-light",
    "Watchman's night light",
    "Lighting/Candles & flames",
    "candlestick helmet",
    "iron brass wax",
    (21, 14),
    "A stub of tallow burns in a retired helmet. At rest the brass rim "
    "sits on the table. A light socket marks the flame for a separate lamp in the room.",
    small=True,
    states={
        "lit": "Play Flicker for a wavering flame above the wick.",
        "out": "A cold wick and hardened wax under the same socket.",
    },
)
def helm_light(state):
    m = Piece(320, ao=0.027, floor=True)
    m.lathe(
        [
            (0, 0.144),
            (0.111, 0.096),
            (0.146, 0.002),
            (0.153, 0.01),
            (0.142, 0.049),
            (0.135, 0.087),
            (0.116, 0.126),
            (0.085, 0.154),
            (0.054, 0.172),
            (0, 0.18),
        ],
        32,
        helmet,
    )
    m.lathe(
        [
            (0.138, 0.005),
            (0.149, 0),
            (0.157, 0.003),
            (0.158, 0.013),
            (0.148, 0.047),
            (0.141, 0.052),
            (0.133, 0.047),
            (0.138, 0.005),
        ],
        26,
        bronze(3),
    )
    m.box((0, 0.005, 0.149), (0.042, 0.126, 0.022), bronze(0, True), 0.006, R=spin(0, -14))
    for k in range(7):
        with m.at(R=spin(360 * k / 7)):
            m.lathe(
                [(0, -0.006), (0.014, -0.003), (0.012, 0.005), (0, 0.009)],
                8,
                iron("392731"),
                at=(0, 0.026, 0.154),
                R=spin(0, 103),
            )
    stud(m, (0, 0.088, 0.14), 0.014)
    for side in (-1, 1):

        def horn(s):
            d = abs(s.w[:, 0]) + 0.12 * s.w[:, 1] + 0.004 * noise(s.w, 19, 4)
            return ramp(
                d,
                (0.155, "885036"),
                (0.181, "c88a51"),
                (0.188, "ae7043"),
                (0.203, "e0ad72"),
                (0.226, "f7d598"),
                (0.255, "fff1bf"),
            )

        with m.at(R=spin(90 * side)):
            m.lathe(
                [(0, -0.02), (0.048, -0.02), (0.053, 0.016), (0.048, 0.022), (0, 0.022)],
                12,
                bronze(5),
                at=(0, 0.092, 0.129),
                R=spin(0, 81),
            )
            m.tube(
                [(0, 0.093, 0.129), (0, 0.108, 0.182), (0, 0.149, 0.222), (0, 0.213, 0.235)],
                [0.043, 0.038, 0.024, 0.006],
                horn,
                n=11,
                steps=3,
                ends=(False, True),
            )

    # A flattened puddle partly hides the socket. Fresh drips run over the steel.
    def gutter(a, r, h):
        g = np.sin(a * 3.0) + 0.51 * np.sin(5 * a - 2)
        return r + (r * 0.055) * g, h + 0.009 * g * ease(0.234, 0.28, h) * ease(0.011, 0.034, r)

    m.lathe(
        [
            (0, 0.152),
            (0.05, 0.15),
            (0.075, 0.16),
            (0.07, 0.177),
            (0.048, 0.191),
            (0.046, 0.25),
            (0.05, 0.283),
            (0.045, 0.294),
            (0.031, 0.288),
            (0.022, 0.27),
            (0, 0.267),
        ],
        24,
        tallow,
        shape=gutter,
    )
    for angle, h in ((-18, 0.091), (44, 0.123), (181, 0.115)):
        with m.at(R=spin(angle)):
            m.tube(
                [(0, 0.167, 0.029), (0, 0.164, 0.066), (0, 0.138, 0.104), (0, h, 0.13 - (h - 0.091) * 0.5)],
                [0.016, 0.019, 0.009, 0.012],
                tallow,
                n=8,
                steps=2,
                ends=(False, True),
            )
    m.tube([(0, 0.261, 0), (0.004, 0.302, 0.001)], 0.005, iron("312333"), 8)
    if state == "lit":
        m.clip("Flicker", {"Flame": flame(m, "Flame", (0.004, 0.291, 0), 0.124, 0.021, 2, n=12)})
    m.socket("light", (0.004, 0.337, 0))
    return m

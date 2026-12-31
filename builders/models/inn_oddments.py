"""Small absurdities for the kitchen. They can be left at rest or played once."""

from cook_paint import enamel, iron, steel
from handpaint import ease, lay, noise, np, pi, ramp, rounded, shade, spin
from inn import model
from inn_finish import MARINE, Piece, bronze


def butter(s):
    n = noise(s.p, 25, 7)
    c = ramp(
        s.n[:, 1] + n * 0.078, (-1, "d78427"), (-0.2, "e8ad33"), (0.47, "ffda62"), (0.78, "ffe784"), (1, "ffed9f")
    )
    c = shade(c, 0.023 * noise(s.w, 13, 5))
    # The knife stopped after three shallow scores in the cold butter.
    x = s.w[:, 0] + 0.087 * s.w[:, 2] + 0.0007 * n
    for u in (0.012, 0.051, 0.092):
        c = lay(c, "c8761f", 0.46 * ease(0.0034, 0.001, abs(x - u)) * ease(0.086, 0.134, s.w[:, 1]))
    c = lay(c, "bf741f", 0.46 * ease(0.93, 1.44, noise(s.p, 58, 1)))
    return c


def fuller(s):
    c = steel("82a4b6", "y", seed=1)(s)
    c = lay(c, "ecf0d1", 0.90 * ease(0.70, 0.78, abs(s.x) / (0.031 + 0.063 * s.y)))
    c = lay(c, "4a4256", 0.78 * ease(0.006, 0.003, abs(s.x)))
    c = lay(c, "fffbea", 0.42 * ease(0.014, 0.001, abs(s.y + 1.16 * s.x - 0.099)))
    return lay(c, "d2bd75", 0.84 * ease(0.095, 0.061, s.y + 0.005 * noise(s.p, 36, 5)))


def leather(s):
    h = s.y + 0.019 * s.a / (2 * pi)
    c = ramp(s.n[:, 1], (-1, "322031"), (0, "94352b"), (1, "de7351"))
    c = lay(c, "43202a", 0.77 * ease(0.003, 0.0004, abs(h % 0.019 - 0.008)))
    c = lay(c, "d47b4e", 0.61 * ease(0.003, 0.001, abs(h % 0.019 - 0.005)))
    return shade(c, 0.04 * noise(s.w, 19, 4))


def blade(m):
    outline = [
        (0.032, 0),
        (0.022, -0.009),
        (0, -0.012),
        (-0.022, -0.009),
        (-0.032, 0),
        (-0.022, 0.009),
        (0, 0.012),
        (0.022, 0.009),
    ]
    m.prism(
        outline,
        [(np.array(outline) * 0.66, 0), (0, 0.076), (np.array(outline) * 1.44, 0.19)],
        fuller,
        crease=29,
        density=1.65,
    )
    # The recurved cross guard and disk pommel are cast in brass. Both faces carry the same inset.
    guard = [
        (-0.122, 0.014),
        (-0.086, 0.001),
        (-0.037, -0.011),
        (0, -0.012),
        (0.037, -0.011),
        (0.086, 0.001),
        (0.122, 0.014),
        (0.114, 0.036),
        (0.081, 0.024),
        (0.035, 0.018),
        (0, 0.035),
        (-0.035, 0.018),
        (-0.081, 0.024),
        (-0.114, 0.036),
    ]
    with m.at((0, 0.196, -0.021), spin(0, 90)):
        m.prism(guard, [(0.004, 0), (0, 0.004), (0, 0.038), (0.004, 0.042)], bronze(4))
    for side in (-1, 1):
        m.slab(
            (side * 0.11, 0.151, 0),
            (0.023, 0.039, 0.047),
            bronze(2),
            r=0.004,
            b=0.003,
            seg=1,
            R=spin(0, 0, -20 * side),
        )
    m.lathe([(0, 0.2), (0.023, 0.2), (0.021, 0.242), (0.019, 0.31), (0.019, 0.317), (0, 0.317)], 16, leather)
    for h in (0.204, 0.307):
        m.lathe([(0, h), (0.027, h), (0.029, h + 0.004), (0.026, h + 0.016), (0, h + 0.016)], 16, bronze(5))
    m.lathe(
        [(0, -0.018), (0.03, -0.018), (0.036, -0.011), (0.036, 0.011), (0.03, 0.018), (0, 0.018)],
        20,
        bronze(2),
        at=(0, 0.347, 0),
        R=spin(0, 90),
    )
    inset = enamel("267261", lit="a1eed0", worn=0.24)
    for yaw in (0, 180):
        with m.at(R=spin(yaw)):
            for y, z, r in ((0.193, 0.022, 0.015), (0.347, 0.018, 0.022)):
                m.lathe(
                    [(0, -0.004), (r, -0.004), (r, 0.002), (0.6 * r, 0.008), (0, 0.009)],
                    12,
                    inset,
                    at=(0, y, z),
                    R=spin(0, 90),
                )
    m.socket("grip", (0, 0.259, 0))


@model(
    "butter-sword",
    "Sword in the butter",
    "Kitchen/Serving",
    "butter-dish sword",
    "ceramic steel brass",
    (29, 14),
    "The previous guest tried to spread the butter. "
    "Play Wobble once to see how that went. The dish stays put on the table.",
    small=True,
)
def butter_sword():
    m = Piece(384, ao=0.042, floor=True)
    lip = rounded(0.483, 0.292, 0.072, 5)

    def dish(s):
        c = enamel(MARINE, seed=3, under="f1c488", worn=0.32)(s)
        c = lay(c, "f9e9bf", ease(0.051, 0.053, s.y))
        c = lay(c, "dfa742", ease(0.004, 0.001, abs(s.y - 0.045)))
        return c

    m.prism(
        lip,
        [
            (0.048, 0),
            (0.035, 0.006),
            (0.022, 0.015),
            (0, 0.049),
            (0.003, 0.056),
            (0.014, 0.055),
            (0.029, 0.033),
            (0.038, 0.026),
        ],
        dish,
    )
    m.slab((-0.038, 0.026, 0), (0.289, 0.116, 0.167), butter, r=0.017, b=0.012, seg=4, soft=2, density=1.5)
    for j, (x, z, a) in enumerate(((0.153, -0.009, 6), (0.15, 0.015, -7))):
        m.slab((x, 0.026 + j * 0.021, z), (0.061, 0.021, 0.137), butter, r=0.008, b=0.004, R=spin(a))
    with m.joint("Sword", (-0.049, 0.131, 0)), m.at((-0.037, 0.069, 0), spin(-4, 0, 11)):
        blade(m)
    m.clip(
        "Wobble",
        {
            "Sword": {
                "rotation": [
                    (t, 0, q * 0.17, q)
                    for t, q in (
                        (0, 0),
                        (0.1, -8),
                        (0.2, 7.2),
                        (0.3, -5.1),
                        (0.4, 3.7),
                        (0.5, -1.9),
                        (0.6, 1.1),
                        (0.7, -0.4),
                        (0.8, 0),
                    )
                ]
            }
        },
    )
    return m


def pot_tin(s):
    gap = noise(s.w, 13, 4)
    c = ramp(
        s.y + 0.011 * gap,
        (0, "3c2d3b"),
        (0.068, "87332b"),
        (0.14, "c9592c"),
        (0.209, "e78536"),
        (0.241, "f0a443"),
        (0.33, "873628"),
    )
    c = shade(c, 0.045 * noise(s.p, 36, 5))
    return lay(c, "704034", 0.63 * ease(0.006, 0.002, abs(s.y - 0.085)))


def dragon(m):
    # Hollow spout with an elliptical, flared mouth. Loft it round a curved centreline.
    profile = [
        (0.118, 0.128, 0.061, 0.073, 15),
        (0.209, 0.159, 0.055, 0.057, 35),
        (0.238, 0.197, 0.042, 0.051, 68),
        (0.245, 0.242, 0.039, 0.046, 79),
        (0.254, 0.283, 0.046, 0.055, 62),
        (0.276, 0.31, 0.052, 0.061, 39),
        (0.303, 0.326, 0.048, 0.055, 24),
        (0.322, 0.335, 0.037, 0.044, 13),
        (0.346, 0.339, 0.039, 0.045, 18),
        (0.365, 0.348, 0.044, 0.051, 29),
        (0.374, 0.352, 0.036, 0.045, 29),
        (0.372, 0.351, 0.026, 0.032, 29),
        (0.341, 0.337, 0.019, 0.028, 22),
        (0.309, 0.327, 0.015, 0.019, 22),
    ]
    rings = []
    for x, y, h, w, angle in profile:
        a = -np.arange(16) * np.pi / 8
        t = np.deg2rad(angle)
        rings.append(
            np.column_stack((x - h * np.sin(t) * np.sin(a), y + h * np.cos(t) * np.sin(a), w * np.cos(a)))
        )

    def glaze(s):
        c = enamel("267269", lit="92c79f", worn=0.43)(s)
        c = lay(c, "edb253", ease(0.0, 0.009, s.x + 0.43 * (s.y - 0.34) - 0.348))
        return lay(
            c,
            "352239",
            ease(0.027, 0.022, np.hypot(s.y - 0.334 - 0.38 * (s.x - 0.34), 0.8 * s.z)) * ease(0.329, 0.342, s.x),
        )

    m.loft(rings, glaze, crease=68)
    m.socket("spout", (0.374, 0.352, 0))
    for side in (-1, 1):
        m.tube(
            [(0.259, 0.339, 0.038 * side), (0.224, 0.368, 0.055 * side), (0.21, 0.404, 0.059 * side)],
            [0.021, 0.015, 0.003],
            bronze(2),
            n=9,
            steps=3,
            ends=(False, True),
        )
        m.pillow(
            (0.281, 0.32, 0.054 * side),
            (0.041, 0.043, 0.021),
            bronze(4),
            n=10,
            rows=6,
            square=1,
            puff=1,
            crease=78,
        )
        m.pillow(
            (0.284, 0.326, 0.064 * side),
            (0.013, 0.027, 0.008),
            iron("281933"),
            n=8,
            rows=4,
            square=1,
            puff=1,
            crease=86,
        )


@model(
    "dragon-kettle",
    "Whistling dragon kettle",
    "Kitchen/Cooking",
    "kettle dragon",
    "copper brass iron",
    (21, 19),
    "A copper kettle with a curled tail for a handle. "
    "Play Rattle for the lid, and put a wisp of steam at the spout.",
    small=True,
)
def kettle():
    m = Piece(384, ao=0.043, floor=True)
    m.lathe(
        [
            (0, 0),
            (0.142, 0),
            (0.174, 0.012),
            (0.197, 0.052),
            (0.204, 0.116),
            (0.192, 0.174),
            (0.158, 0.226),
            (0.113, 0.257),
            (0.11, 0.275),
            (0.096, 0.275),
            (0.093, 0.243),
            (0, 0.219),
        ],
        30,
        pot_tin,
        crease=65,
    )
    m.lathe([(0.106, 0.25), (0.121, 0.254), (0.118, 0.272), (0.106, 0.275), (0.106, 0.25)], 20, bronze(3))
    with m.joint("Lid", (0, 0.275, 0)):
        m.lathe(
            [
                (0, 0.271),
                (0.114, 0.271),
                (0.127, 0.277),
                (0.124, 0.289),
                (0.107, 0.295),
                (0.063, 0.312),
                (0, 0.315),
            ],
            28,
            enamel(MARINE),
        )
        m.lathe(
            [
                (0, 0.306),
                (0.031, 0.306),
                (0.025, 0.328),
                (0.042, 0.341),
                (0.04, 0.359),
                (0.023, 0.374),
                (0, 0.378),
            ],
            14,
            bronze(4),
            crease=68,
        )
    m.clip(
        "Rattle",
        {
            "Lid": {
                "rotation": [
                    (t, 0, 0, r)
                    for t, r in (
                        (0, 0),
                        (0.096, -3),
                        (0.15, 1),
                        (0.25, 0),
                        (0.36, 4),
                        (0.44, -2),
                        (0.5, 0),
                        (0.72, 0),
                    )
                ],
                "translation": [
                    (t, 0, d, 0)
                    for t, d in (
                        (0, 0),
                        (0.096, 0.012),
                        (0.15, 0.004),
                        (0.25, 0),
                        (0.36, 0.013),
                        (0.44, 0.006),
                        (0.5, 0),
                        (0.72, 0),
                    )
                ],
            }
        },
    )
    dragon(m)
    # A crocodile-tail loop with a turned brass heel.
    m.tube(
        [
            (-0.168, 0.07, 0),
            (-0.277, 0.085, 0),
            (-0.333, 0.163, 0),
            (-0.312, 0.258, 0),
            (-0.24, 0.276, 0),
            (-0.173, 0.207, 0),
            (-0.121, 0.169, 0),
        ],
        [0.035, 0.026, 0.023, 0.022, 0.024, 0.027, 0.022],
        enamel(MARINE),
        n=10,
        steps=4,
        ends=(False, False),
        crease=72,
    )
    m.socket("grip", (-0.327, 0.176, 0))
    m.lathe(
        [(0, -0.014), (0.044, -0.014), (0.042, 0.014), (0, 0.014)],
        14,
        bronze(2),
        at=(-0.218, 0.0722, 0),
        R=spin(0, 0, 84),
    )
    m.lathe([(0.188, 0.148), (0.204, 0.149), (0.199, 0.164), (0.183, 0.165), (0.188, 0.148)], 28, bronze(4))
    return m

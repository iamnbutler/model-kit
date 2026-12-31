"""The inn's cider-brown and oat slipware. No lighting rig or environment map needed."""

from handpaint import ease, lay, noise, np, ramp, shade, spin
from inn import model
from inn_finish import Piece


def slip(c, s):
    clay = noise(s.p, 19, 5)
    c = shade(c, 0.056 * clay + 0.022 * noise(s.p, 87, 1))
    return lay(c, "683224", 0.72 * ease(0.94, 1.24, noise(s.p, 66, 4)))


def cider(s):
    return slip(ramp(s.n[:, 1], (-1, "623235"), (0, "994126"), (0.46, "c66629"), (1, "f4ac51")), s)


def tankard_paint(dirty):
    def paint(s):
        a, y = s.a, s.y
        n = noise(s.p, 8, 2)
        h = y + 0.0016 * np.sin(a * 3 + 0.4) + 0.0012 * n
        v = 0.35 * s.n[:, 1] + 0.05 * n
        c = ramp(
            h + 0.001 * n,
            (0, "703834"),
            (0.023, "ae6640"),
            (0.037, "69302a"),
            (0.041, "f3c27a"),
            (0.092, "ffe6b4"),
            (0.168, "f1ce93"),
        )
        c = shade(c, v * 0.33 + 0.018 * np.sin(375 * h))
        # Combed slip below the dipped shoulder. The little leaves are paired brush strokes.
        for d in (-1, 1):
            t = a * 15 + 0.05 * d
            x, z = np.sin(t) * 0.020, (h - 0.079) * d - 0.011
            leaf = np.hypot((x - z * 0.95) / 0.0087, (z + x * 0.56) / 0.017)
            c = lay(c, "326460", ease(1.07, 0.7, leaf) * (np.cos(t) > 0))
        c = lay(c, "bf6b28", ease(0.006, 0.002, np.hypot(0.027 * np.cos(a * 7.5), h - 0.079)))
        for line in (0.052, 0.105):
            c = lay(c, "743a2d", ease(0.0035, 0.0012, abs(h - line)))
        drips = 0.027 * np.maximum(0, np.cos(11 * a + 0.4 * n)) ** 8 * (0.58 + 0.42 * np.sin(4 * a))
        inside = (s.x * s.n[:, 0] + s.z * s.n[:, 2]) < -0.022
        mask = ease(0.149, 0.152, h + drips + 0.003 * n)
        glaze = ramp(
            h + v * 0.048 + drips * ease(0.205, 0.145, h),
            (0.11, "682625"),
            (0.169, "a34520"),
            (0.197, "bd5a22"),
            (0.222, "8a331f"),
            (0.239, "ee923b"),
            (0.252, "6a2d22"),
            (0.267, "e89442"),
            (0.275, "ffd37b"),
        )
        c += (glaze - c) * mask[:, None]
        c = lay(c, "efd5a5", ((inside & (h < 0.235)) | ((y < 0.034) & (s.n[:, 1] > 0.8))) * 0.96)
        if dirty:
            tide = 0.19 + s.x * 0.105 + n * 0.013
            c = lay(c, "af541d", 0.69 * inside * ease(tide + 0.01, tide, h) * ease(0.07, 0.008, tide - h))
            c = lay(c, "874022", 0.95 * ease(0.033, 0.025, h + 0.002 * n) * (s.n[:, 1] > 0.8))
            stain = np.abs(np.sin(a + 0.22) + n * 0.019 + 0.036 * np.sin(y * 49))
            width = 0.043 + 0.095 * ease(0.209, 0.254, y) + 0.026 * ease(0.009, 0.001, abs(y - 0.127))
            c = lay(
                c,
                "793314",
                0.67
                * ease(width + 0.03, width - 0.021, stain)
                * (np.cos(a) > 0)
                * ease(0.12, 0.127, y)
                * (0.82 + 0.31 * n),
            )
        return slip(c, s)

    return paint


def froth(s):
    c = ramp(
        s.n[:, 1] + 0.2 * noise(s.w, 18, 6),
        (-0.9, "bb6d37"),
        (-0.2, "ecad55"),
        (0.3, "ffe0a0"),
        (0.67, "fff0c8"),
        (1, "fff7da"),
    )
    return lay(c, "cd873e", ease(0.74, 1.23, noise(s.w, 38, 3)) * 0.8)


@model(
    "tankard",
    "Salt-glazed tankard",
    "Kitchen/Drinkware",
    "tankard mug",
    "ceramic",
    (-24, 17),
    "A tall slipware mug with a pulled handle on +X and a double row of barley. "
    "The pivot is under the foot. Turn the handle out at a place setting.",
    small=True,
    states={
        "empty": "Rinsed out for the next round.",
        "full": "A fresh pour with a head of foam running down the side.",
        "dirty": "A last sip in the foot and a tide mark left inside.",
    },
)
def tankard(state):
    m = Piece(448, ao=0.039, floor=True)
    # Match the cooking set mug foot and clear the fork as a guest takes a bite.
    m.size = 0.65
    m.lathe(
        [
            (0, 0.005),
            (0.078, 0.005),
            (0.084, 0),
            (0.101, 0),
            (0.110, 0.006),
            (0.112, 0.017),
            (0.11, 0.029),
            (0.103, 0.034),
            (0.11, 0.065),
            (0.114, 0.117),
            (0.11, 0.161),
            (0.101, 0.217),
            (0.101, 0.227),
            (0.106, 0.234),
            (0.108, 0.245),
            (0.104, 0.251),
            (0.097, 0.253),
            (0.09, 0.248),
            (0.088, 0.237),
            (0.096, 0.157),
            (0.101, 0.102),
            (0.092, 0.044),
            (0.081, 0.026),
            (0, 0.026),
        ],
        32,
        tankard_paint(state == "dirty"),
        crease=65,
    )
    m.tube(
        [
            (x, y, 0)
            for x, y in (
                (0.096, 0.201),
                (0.151, 0.222),
                (0.191, 0.208),
                (0.207, 0.166),
                (0.192, 0.113),
                (0.146, 0.072),
                (0.099, 0.06),
            )
        ],
        [0.021, 0.018, 0.016, 0.015, 0.023],
        cider,
        n=12,
        squash=0.8,
        ref=(0, 0, 1),
        steps=3,
        ends=(False, False),
    )
    m.socket("grip", (0.201, 0.148, 0))
    m.socket("rim", (0, 0.253, 0))
    m.socket("top", (0, 0.236, 0))
    if state == "full":

        def cap(a, r, y):
            return r, y + r * (0.07 * np.sin(a * 3.0) + 0.045 * np.cos(a * 5))

        m.lathe(
            [
                (0, 0.219),
                (0.087, 0.219),
                (0.095, 0.242),
                (0.100, 0.257),
                (0.091, 0.274),
                (0.066, 0.281),
                (0.029, 0.29),
                (0, 0.289),
            ],
            25,
            froth,
            shape=cap,
        )
        m.tube(
            [
                (-0.023, 0.261, 0.052),
                (-0.033, 0.261, 0.079),
                (-0.043, 0.251, 0.096),
                (-0.048, 0.234, 0.101),
                (-0.052, 0.216, 0.096),
            ],
            [0.023, 0.023, 0.018, 0.015, 0.013],
            froth,
            n=10,
            steps=3,
            ref=(1, 0, 0),
        )
        for x, y, z, r in (
            (0.012, 0.244, 0.076, 0.028),
            (-0.062, 0.242, 0.06, 0.030),
            (-0.005, 0.274, -0.028, 0.022),
            (-0.035, 0.275, 0.033, 0.011),
        ):
            m.pillow((x, y, z), (r * 2, r * 1.7, r * 2), froth, n=11, rows=6, square=1, puff=1, crease=81)
    return m


def trencher_paint(dirty):
    def paint(s):
        n = noise(s.p, 15, 1)
        a = s.a + 0.002 * n
        t = s.r + 0.0019 * np.sin(5 * a) + 0.0008 * n
        c = ramp(
            t,
            (0, "fbe6b8"),
            (0.181, "f7d8a2"),
            (0.193, "ce9259"),
            (0.20, "faddaa"),
            (0.207, "fbd998"),
            (0.209, "994023"),
            (0.215, "bd552c"),
            (0.218, "fff1c0"),
            (0.221, "fae1a9"),
            (0.224, "275653"),
            (0.25, "347469"),
            (0.252, "fce5aa"),
            (0.258, "e9bc74"),
            (0.263, "ab4527"),
            (0.27, "81382c"),
        )
        cut = abs(t - 0.238 - 0.0079 * np.sin(a * 22))
        c = lay(c, "efb74d", ease(0.0032, 0.001, cut))
        spots = np.hypot(t - 0.238 + 0.006 * np.sin(a * 22), np.cos(a * 22) * 0.01)
        c = lay(c, "fce8b6", ease(0.0045, 0.002, spots))
        c = lay(c, "b8683e", 0.82 * ease(0.007, -0.002, s.y))
        if dirty:
            x, z = s.x * 0.9 + 0.026, s.z
            d = np.hypot(x, z) + 0.008 * n
            c = lay(
                c,
                "be5428",
                (
                    0.25 * ease(0.155, 0.12, d)
                    + 0.7 * ease(0.029, 0.01, abs(d - 0.096)) * ease(-0.02, 0.051, z + 0.055 + n * 0.032)
                )
                * (s.n[:, 1] > 0),
            )
            for j in range(4):
                mark = np.abs(z - 0.067 - j * 0.012 - 0.21 * x - x * x * 1.2)
                c = lay(c, "fad6a1", 0.94 * ease(0.005, 0.002, mark) * ease(0.11, 0.044, abs(x)) * (s.n[:, 1] > 0))
        return slip(c, s)

    return paint


@model(
    "trencher",
    "Barley inn plate",
    "Kitchen/Tableware",
    "plate dish",
    "ceramic",
    (-16, 36),
    "A slip-trailed plate with a green braided rim. The well and food socket match "
    "the 0.38 m well of the cooking set at 0.022 m.",
    small=True,
    states={
        "clean": "Clean earthenware ready for supper.",
        "dirty": "A fork has gone through the gravy and left a few peas behind.",
    },
)
def trencher(state):
    m = Piece(512, ao=0.03, floor=True)
    m.lathe(
        [
            (0, 0.009),
            (0.143, 0.009),
            (0.149, 0),
            (0.164, 0),
            (0.17, 0.009),
            (0.19, 0.009),
            (0.209, 0.015),
            (0.24, 0.037),
            (0.263, 0.046),
            (0.27, 0.052),
            (0.27, 0.058),
            (0.266, 0.064),
            (0.259, 0.065),
            (0.232, 0.05),
            (0.203, 0.026),
            (0.19, 0.022),
            (0, 0.022),
        ],
        56,
        trencher_paint(state == "dirty"),
        crease=53,
    )
    m.socket("top", (0, 0.022, 0))
    if state == "dirty":
        peas = [(-0.122, 0.036), (-0.084, 0.007), (0.094, -0.112)]
        for x, z in peas:
            m.pillow(
                (x, 0.022, z),
                (0.034, 0.031, 0.031),
                lambda s: ramp(s.n[:, 1], (-1, "364029"), (0.27, "7b9e3e"), (1, "c7cd53")),
                n=12,
                rows=6,
                square=0.97,
                puff=0.95,
            )
        for x, z, d, h in ((0.12, 0.05, 18, 0.018), (0.085, 0.069, 64, 0.026), (-0.111, -0.073, -27, 0.019)):
            m.slab((x, 0.021, z), (h * 1.41, h * 0.69, h), cider, r=0.006, b=0.004, seg=2, R=spin(d))
    return m

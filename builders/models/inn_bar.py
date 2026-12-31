"""Inn counter and high plate rack. Customers stand on +Z, the cook on -Z."""

from cook_paint import enamel, iron
from handpaint import ease, lay, noise, np, spin
from inn import model
from inn_finish import BEER, DARK, FORGE, MARINE, OAK, Piece, board, bronze, stud


def scrubbed(seed, rings):
    """The pale part of the bartop gets scrubbed. Traces of old mugs linger at the edge."""
    base = board(("b8753e", "bb7b44", "c3874c", "b9763b")[seed], "x", seed + 3, knot=True)

    def paint(s):
        c = base(s)
        n = noise(s.w, 12, 6)
        x, z = s.w[:, 0], s.w[:, 2]
        c = lay(c, "f4c986", 0.17 * ease(-0.18, 0.29, z + 0.06 * n))
        for a, b, r in rings:
            d = np.hypot(x - a, z - b) + 0.0015 * n
            wet = ease(0.012, 0.003, abs(d - r)) * ease(-0.92, 0.42, n + 0.28 + 3 * (x - a))
            c = lay(c, "6c361b", (0.05 * ease(r, r - 0.004, d) + 0.41 * wet) * (s.n[:, 1] > 0.8))
        return c

    return paint


def worktop(m, rings=()):
    for j in range(4):
        m.box((0, 0.81, (j - 1.5) * 0.25), (1, 0.09, 0.25), scrubbed(j, rings), 0.007, density=1.6)
    for s in (-1, 1):
        m.box((0, 0.769, s * 0.419), (0.992, 0.044, 0.099), board(DARK), 0.006)
        m.box((0, 0.777, s * 0.47), (0.975, 0.019, 0.01), bronze(), 0.003, mat="matt")
    m.socket("top", (0, 0.9, 0))


def hasp(m, x, y, z, width=0.123):
    """A hanging bronzed bail on two lugs. Mount in front of a drawer."""
    for s in (-1, 1):
        stud(m, (x + s * width / 2, y, z), 0.026)
    m.tube(
        [
            (x + dx * width, y + dy, z + dz)
            for dx, dy, dz in (
                (-0.5, 0, 0.004),
                (-0.49, -0.022, 0.037),
                (-0.33, -0.049, 0.046),
                (0.33, -0.049, 0.046),
                (0.49, -0.022, 0.037),
                (0.5, 0, 0.004),
            )
        ],
        0.0115,
        bronze(5),
        n=9,
        mat="matt",
    )


def knee(m, x, y, z, width, depth, height, seed):
    """Concave timber bracket in a YZ plane. The upright is at z, with the tip at z + depth."""
    shape = [(0, 0), (depth, 0), (depth, -0.16 * height)]
    for t in np.linspace(0.12, 1.36, 5):
        shape.append((depth * (1 - 0.84 * np.sin(t)), -height * (1 - 0.84 * np.cos(t))))
    shape.extend([(0.16 * depth, -height), (0, -height)])
    with m.at((x - width / 2, y, z), np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]])):
        m.prism(shape, [(0.004, 0), (0, 0.004), (0, width - 0.004), (0.004, width)], board(OAK, "x", seed))


@model(
    "counter",
    "Oak tavern pass",
    "Furniture/Shop fittings",
    "bar counter",
    "wood brass iron",
    (28, 18),
    "A scrubbed oak counter with a brass foot rail, two drawers and a low shelf for the cook. "
    "Serve from −Z towards +Z. Join along X on metre centres. The uninterrupted top sits at 0.9 m.",
    states={
        "run": "Straight section for the middle of a long bar.",
        "left": "A finished end at −X, on the left when seen from the dining room.",
        "right": "A finished end at +X, on the right when seen from the dining room.",
        "single": "Both ends capped for a freestanding pass.",
    },
)
def counter(state):
    m = Piece(512, ao=0.12, floor=True)
    left, right = state in ("left", "single"), state in ("right", "single")
    stain = (0.31 if not left else -0.27, 0.282, 0.112)
    worktop(m, [stain, (stain[0] + 0.016, 0.259, 0.109)] if left or right else ())
    m.socket("serve", (0, 0.9, 0.225))
    m.socket("receive", (0, 0.9, -0.225))
    m.socket("shelf", (0, 0.155, -0.07), 180)
    for j in range(7):
        x = (j - 3) * 0.114
        m.box(
            (x, 0.103, 0.306),
            (0.114, 0.664, 0.076),
            enamel(("255952", "2c6860", "316860", "245e58")[j % 4], seed=j, under="aa6a3b"),
            0.006,
        )
    for x, cap in ((-0.428, left), (0.428, right)):
        s = np.sign(x)
        m.box((x, 0.092, -0.004), (0.063, 0.702, 0.643), board("734329", "y", 8, True), 0.006)
        for z in (-0.341, 0.348):
            m.box((x, 0, z), (0.117, 0.803, 0.114), board(OAK, "y", 3), 0.012)
            m.box((x, 0.022, z), (0.134, 0.122, 0.131), board(DARK, "y", 1), 0.011)
            m.box((x, 0.106, z), (0.138, 0.05, 0.135), iron(), 0.005, mat="matt")
        if cap:
            with m.at((s * 0.45, 0, 0), spin(90 * s)):
                for j in range(5):
                    m.box(((j - 2) * 0.116, 0.16, 0), (0.116, 0.529, 0.044), enamel(MARINE, seed=j + 5), 0.005)
                for h in (0.108, 0.64):
                    m.box((0, h, 0.009), (0.597, 0.11, 0.058), board(OAK), 0.006)
                    for a in (-0.226, 0.226):
                        stud(m, (a, h + 0.056, 0.038), 0.014)
                m.beam((-0.243, 0.212, 0.012), (0.245, 0.647, 0.012), 0.084, 0.047, board(BEER, "y"))
        else:
            for h in (0.118, 0.673):
                m.box((x, h, -0.004), (0.119, 0.085, 0.61), board(OAK, "z"), 0.007)
    # Working face. The shelf runs under the drawers, accessible from behind.
    m.box((0, 0.089, -0.018), (0.822, 0.066, 0.711), board(OAK, "x", 5), 0.008)
    m.box((0, 0.49, -0.02), (0.814, 0.043, 0.702), board(DARK), 0.006)
    m.box((0, 0.532, -0.037), (0.808, 0.254, 0.612), board(DARK), 0.008)
    with m.at(R=spin(180)):
        for x in (-0.182, 0.182):
            m.box((x, 0.539, 0.369), (0.355, 0.214, 0.063), board("96512f", "x", 4, True), 0.009)
            m.box((x, 0.563, 0.401), (0.306, 0.166, 0.02), board(BEER), 0.006)
            hasp(m, x, 0.671, 0.41)
    # Customer face. The moulding stays well behind the round foot rail.
    for y, h in ((0.079, 0.134), (0.65, 0.128)):
        m.box((0, y, 0.366), (0.782, h, 0.073), board(OAK), 0.006)
        m.box((0, y + h - 0.033, 0.403), (0.776, 0.036, 0.028), board(BEER), 0.006)
    for s in (-1, 1):
        x = s * 0.334
        m.beam((x, 0.34, 0.363), (s * 0.08, 0.687, 0.363), 0.079, 0.053, board("935432", "y", 9))
        for v in (0.13, 0.77):
            stud(m, (x * (1 - v) + s * 0.08 * v, 0.34 + 0.347 * v, 0.389), 0.013, gold=False)
        for y in (0.278, 0.708):
            stud(m, (s * 0.428, y, 0.403), 0.021)
        m.box((x, 0.179, 0.426), (0.042, 0.054, 0.09), iron(), 0.007, mat="matt")
    a, b = (-0.445 if left else -0.5), (0.445 if right else 0.5)
    m.lathe(
        [(0, a), (0.022, a), (0.024, a + 0.002), (0.024, b - 0.002), (0.022, b), (0, b)],
        16,
        bronze(),
        at=(0, 0.21, 0.469),
        R=spin(0, 0, -90),
        mat="matt",
    )
    for x in (-0.334, 0.334):
        m.tube([(x - 0.021, 0.21, 0.469), (x + 0.021, 0.21, 0.469)], 0.031, bronze(3, True), 16, mat="matt")
    return m


@model(
    "plate-rack",
    "Carved plate rack",
    "Furniture/Shelves & racks",
    "shelf rack",
    "wood brass iron",
    (30, 15),
    "Oak shelves with two brass lips and three iron hooks. Mount the back at Z 0 and face into +Z. "
    "Place the lower board base at 1.24 m for a cook to reach it.",
)
def rack():
    m = Piece(448, ao=0.073)
    for i, y in enumerate((0, 0.405)):
        m.box((0, y, 0.176), (0.99, 0.054, 0.35), board(BEER, "x", 7 + i, True), 0.008)
        m.box((0, y + 0.029, 0.336), (0.994, 0.056, 0.039), board(OAK), 0.006)
        m.box((0, y + 0.055, 0.356), (0.986, 0.015, 0.01), bronze(), 0.002, mat="matt")
        m.socket("upper" if i else "top", (0, y + 0.054, 0.181))
        for j in (-1, 1):
            m.socket(("upper" if i else "lower") + ("-left" if j < 0 else "-right"), (j * 0.228, y + 0.054, 0.181))
    for x in (-0.419, 0.419):
        m.box((x, -0.227, 0.041), (0.089, 0.786, 0.082), board(DARK, "y", 5), 0.01)
        for y in (0, 0.405):
            knee(m, x, y + 0.005, 0.061, 0.072, 0.259, 0.187, 3)
            stud(m, (x, y + 0.029, 0.355), 0.017)
    m.box((0, -0.126, 0.057), (0.81, 0.113, 0.061), board(OAK), 0.008)
    for i, x in enumerate((-0.265, 0, 0.265)):
        stud(m, (x, -0.061, 0.088), 0.026)
        m.tube(
            [(x, -0.056, 0.089), (x, -0.102, 0.122), (x, -0.148, 0.133), (x, -0.156, 0.164), (x, -0.122, 0.185)],
            0.011,
            iron(FORGE),
            8,
            mat="matt",
        )
        m.socket(f"hook-{i + 1}", (x, -0.145, 0.15))
    return m

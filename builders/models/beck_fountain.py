"""The two-level drinking fountain on Rose Steps. Built by beck_furniture.py."""

from math import cos, pi, sin, sqrt, tau

import numpy as np
from mesh import Mesh, O, V, X, Y, Z, unit

IRON, DARK, VERDIGRIS = "28423f", "222f32", "4c7d70"
BRASS, GOLD, AMBER = "ae7236", "ecb356", "f7cf81"
WATER, FOAM = "5faeaf", "dcf3e9"


def bird(m):
    """Enamelled finial. The kingfisher perches on a twig above both taps."""
    # Form the body around a tilted axis from bill to tail.
    at = V(0.081, 1.716, 0)
    axis = unit(V(-0.59, 0.81, 0))
    m.lathe(
        at,
        [(0, -0.032), (0.081, 0.025), (0.137, 0.155), (0.129, 0.224), (0.066, 0.294), (0.0, 0.305)],
        10,
        "138895",
        axis=axis,
    )
    m.lathe(
        at + V(-0.047, -0.021, 0),
        [(0, 0.031), (0.079, 0.12), (0.101, 0.18), (0.085, 0.246), (0, 0.283)],
        9,
        "c8682c",
        axis=axis,
    )
    head = V(-0.073, 1.978, 0)
    m.lathe(
        head,
        [
            (0, -0.104),
            (0.089, -0.067),
            (0.108, -0.012, "07495b"),
            (0.114, 0.041, "127484"),
            (0.078, 0.095, "209a9a"),
            (0, 0.117, "39aba0"),
        ],
        10,
        "158684",
    )
    for k in (-1, 1):
        side = k * Z
        # A low layered sweep of blue feathers, ochre ear patch and cream collar.
        m.lathe(
            at + side * 0.113 + 0.009 * Y,
            [(0, -0.091), (0.046, 0.028), (0.076, 0.15), (0.046, 0.224), (0, 0.241)],
            7,
            "185271",
            axis=axis,
        )
        m.lathe(
            at + side * 0.151 + 0.044 * Y,
            [(0, -0.061), (0.027, 0.04), (0.048, 0.132), (0, 0.19)],
            6,
            "257f94",
            axis=axis,
        )
        m.lathe(
            head + side * 0.082 + V(-0.032, -0.041, 0),
            [(0, -0.061), (0.036, -0.02), (0.032, 0.026), (0, 0.045)],
            7,
            "fff0ca",
            axis=X,
        )
        m.lathe(
            head + side * 0.098 + V(0.021, -0.017, 0),
            [(0, -0.046), (0.027, -0.014), (0.019, 0.041), (0, 0.057)],
            7,
            "d9852c",
            axis=X,
        )
        eye = head + side * 0.084 + V(-0.056, 0.014, 0)
        for shift, r, c in [(0, 0.024, AMBER), (0.007, 0.019, "142229"), (0.015, 0.006, "fff6db")]:
            p = eye + shift * side
            m.cylinder(p - 0.015 * side, p + 0.017 * side, r, c, 7, caps=(False, True))
        m.box(
            (0.155, 1.692, 0.035 * k),
            (0.242, 0.027, 0.055),
            "165771",
            R=np.array([[0.94, 0.342, 0], [-0.342, 0.94, 0], [0, 0, 1]]),
            b=0.011,
        )
        m.cylinder((0.012, 1.78, 0.046 * k), (0.007, 1.648, 0.046 * k), 0.015, BRASS, 5, caps=False)
        m.cylinder((-0.041, 1.66, 0.045 * k), (0.031, 1.66, 0.045 * k), 0.017, BRASS, 5)
    m.lathe(
        head + V(-0.077, -0.014, 0),
        [(0.041, 0), (0.032, 0.054), (0, 0.229)],
        6,
        "232e3d",
        axis=unit(-X - 0.163 * Y),
        caps=False,
    )
    m.cylinder((0, 1.631, -0.149), (0, 1.631, 0.149), 0.032, BRASS, 8)


def pedestal(m):
    # Chamfered two-step base, with a wider apron below the lower drinking bowl.
    m.lathe(
        O,
        [
            (0.71, 0),
            (0.71, 0.05),
            (0.674, 0.084, "c8ac88"),
            (0.4, 0.084),
            (0.4, 0.123, "967553"),
            (0.372, 0.151),
        ],
        12,
        "ac8866",
        phase=pi / 12,
    )
    m.lathe(
        O,
        [
            (0.307, 0.135),
            (0.307, 0.191),
            (0.271, 0.223, VERDIGRIS),
            (0.209, 0.238),
            (0.182, 0.334),
            (0.175, 0.414),
            (0.157, 0.443, BRASS),
            (0.157, 0.479),
            (0.119, 0.515),
            (0.119, 1.051),
            (0.156, 1.077),
            (0.156, 1.124, BRASS),
            (0.174, 1.154),
            (0.174, 1.372),
            (0.197, 1.407),
            (0.197, 1.447, GOLD),
            (0.166, 1.459),
            (0.156, 1.513),
            (0.105, 1.577, VERDIGRIS),
            (0.089, 1.606),
        ],
        12,
        IRON,
        phase=pi / 12,
        caps=(False, True),
    )
    for j in range(12):
        t = j * tau / 12
        r = cos(t) * X + sin(t) * Z
        m.cylinder(0.119 * r + 0.466 * Y, 0.119 * r + 1.092 * Y, (0.022, 0.016), "476556", 5, caps=False)
        m.lathe(0.178 * r, [(0, 1.165), (0.028, 1.226), (0.016, 1.337), (0, 1.39)], 5, VERDIGRIS)
        if j % 2:
            m.lathe(0.231 * r, [(0.026, 0.189), (0.018, 0.229), (0, 0.251)], 6, BRASS)
    m.lathe(O, [(0.101, 1.575), (0.114, 1.593), (0.095, 1.627)], 10, BRASS, caps=(False, True))
    bird(m)


def bowl(m, small, wet):
    """The small trough at the back rests on its own foot."""
    s, depth, y, r = (-1, 0.456, 0.343, 0.216) if small else (1, 0.49, 0.937, 0.339)
    center = V(0, y, s * depth)
    if small:
        m.lathe(center, [(0.12, -0.282), (0.115, -0.202), (0.082, -0.139)], 10, IRON, caps=False)
    else:
        for side in [-1, 1]:
            m.pipe(
                [
                    V(0.071 * side, h, d)
                    for h, d in (
                        (0.446, 0.084),
                        (0.502, 0.172),
                        (0.64, 0.251),
                        (0.70, 0.421),
                        (0.768, 0.554),
                    )
                ],
                [0.038, 0.032, 0.023, 0.032, 0.038],
                VERDIGRIS,
                6,
                ref=X,
                caps=False,
            )
        m.cylinder((0, 0.809, 0.048), (0, 0.809, 0.338), 0.047, IRON, 8, caps=False)
    # Rim, rolled inner lip, gently dished basin and bronze drain.
    m.lathe(
        center,
        [
            (0.21 * r, -0.74 * r),
            (0.5 * r, -0.67 * r),
            (0.83 * r, -0.45 * r),
            (0.973 * r, -0.22 * r, VERDIGRIS),
            (r, -0.16 * r, BRASS),
            (r, -0.055 * r, GOLD),
            (0.949 * r, 0, AMBER),
            (0.87 * r, 0, GOLD),
            (0.873 * r, -0.122 * r, VERDIGRIS),
            (0.746 * r, -0.294 * r),
            (0.415 * r, -0.457 * r),
            (0.124 * r, -0.51 * r),
        ],
        16,
        IRON,
    )
    m.cylinder(center - 0.53 * r * Y, center - 0.478 * r * Y, 0.119 * r, BRASS, 10, caps=(False, True))
    for j in range(12):
        a = tau * j / 12
        at = center + (cos(a) * X + sin(a) * Z) * 0.746 * r
        m.lathe(at, [(0, -0.54 * r), (0.074 * r, -0.46 * r), (0, -0.268 * r)], 5, VERDIGRIS)
    h = y + (0.322 if small else 0.353)
    # Swan neck and a dark open nozzle.
    tap = V(0, h, s * (depth - 0.042))
    root = 0.139 if not small else 0.149
    m.cylinder((0, h, s * (root - 0.09)), (0, h, s * (root + 0.02)), 0.083, BRASS, 9)
    m.pipe(
        [
            V(0, h + dy, s * z)
            for z, dy in (
                (root, 0),
                (depth - 0.191, 0.027),
                (depth - 0.119, 0.031),
                (depth - 0.075, 0.012),
                (depth - 0.043, -0.043),
                (depth - 0.042, -0.083),
            )
        ],
        [0.052, 0.042, 0.036, 0.034, 0.033, 0.035],
        BRASS,
        8,
        ref=X,
        caps=False,
    )
    m.lathe(
        tap,
        [
            (0, -0.089),
            (0.026, -0.089),
            (0.028, -0.097),
            (0.046, -0.097, GOLD),
            (0.046, -0.066, GOLD),
            (0.034, -0.052, GOLD),
        ],
        10,
        DARK,
        caps=(False, True),
    )
    if not wet:
        return None
    surface = center - Y * r * 0.141
    m.lathe(
        surface,
        [(0, -0.013), (0.81 * r, -0.012), (0.864 * r, 0), (0.614 * r, 0, "74bfbb"), (0, 0, WATER)],
        20,
        "508c90",
        caps=False,
    )
    t0 = tap - 0.087 * Y
    fall = t0[1] - surface[1] + 0.019
    # A narrow jet falls under gravity and tapers as it accelerates.
    v = 0.465
    end = (sqrt(v * v + 2 * 9.81 * fall) - v) / 9.81
    times = np.linspace(0, end, 8)
    path = [t0 - (v * t + 4.905 * t * t) * Y + s * t * 0.207 * Z for t in times]
    m.pipe(
        path,
        [0.018 * sqrt(v / (v + 9.81 * t)) for t in times],
        ["99c6c3", FOAM, WATER, "88c0be", FOAM, "7cb5b6", WATER, FOAM],
        6,
        ref=X,
        caps=False,
    )
    splash = path[-1] + 0.019 * Y
    m.lathe(
        splash,
        [(0.064, -0.007), (0.046, 0.012), (0.031, 0.009), (0.017, 0.027), (0, 0.021)],
        11,
        "9ce3da",
    )
    return splash


def ripple(m, hit, radius, phase, beats, label):
    """Crests spread from the falling jet. Reset each ring below the surface."""

    def size(t):
        u = (phase + beats * t) % 1
        return 0.15 + 0.85 * u, np.interp(
            u, (0, 0.09, 0.40, 0.81, 0.95, 1), (-0.023, 0.002, 0.004, 0.001, -0.016, -0.023)
        )

    ratio, y = size(0)
    pivot = hit + y * Y
    scale = []
    shift = []
    for j in range(101):
        t = j / 100
        r, dy = size(t)
        scale.append((4.2 * t, r / ratio, 1, r / ratio))
        shift.append((4.2 * t, 0, dy - y, 0))
    m.joint(len(m.faces), label, pivot, {"scale": scale, "translation": shift})
    r = radius * ratio
    m.lathe(
        pivot,
        [(r * 0.93, -0.009), (r * 0.978, 0.005), (r, 0.006, FOAM), (r * 1.045, -0.011)],
        20,
        "a5dfd2",
        caps=False,
    )


def fountain(running=True):
    m = Mesh(rough=0.48, metal=0.21, ao=0.086)
    pedestal(m)
    upper = bowl(m, False, running)
    lower = bowl(m, True, running)
    if running:
        for i, phase in enumerate((0.24, 0.74)):
            ripple(m, upper, 0.238, phase, 3, "Upper ripple " + str(i + 1))
        ripple(m, lower, 0.141, 0.48, 4, "Trough ripple")
    return m

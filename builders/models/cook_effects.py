"""Fire, steam, water and feedback for the cooking game set.

Each effect starts at its pivot and is made of small parts that move, turn and scale.
Parts shrink to nothing at both ends of their path, so every clip loops without a jump.
Fire and sparkles are unlit. Steam and smoke are partly clear, so draw them last.
"""

from cook import entry
from cook_shapes import Random, leaf
from handpaint import (
    Art,
    Piece,
    V,
    cos,
    curve,
    ease,
    lay,
    noise,
    np,
    pi,
    ramp,
    rgb,
    shade,
    sin,
    spin,
    tau,
)

FACING = spin(pitch=90)


def puff_ball(m, i=0, r=0.032, low="cdd5dc", high="ffffff", n=12, mat="haze", lobes=3):
    """A billow of steam, smoke or foam: one ball with smaller ones pressed into it."""

    def paint(s):
        c = ramp(s.n[:, 1], (-0.9, low), (0.1, between(low, high)), (0.75, high))
        return shade(c, 0.04 * noise(s.p / r, 0.8, i, 1))

    def ball(at, r, n):
        t = np.linspace(-pi / 2, pi / 2, max(5, n * 7 // 12) + 1)
        m.lathe(np.column_stack((np.cos(t), np.sin(t))) * r, n, paint, at=at, mat=mat, density=0.6, crease=90)

    ball((0, 0, 0), r * (0.86 if lobes else 1), n)
    for k in range(lobes):
        a = 1.9 * i + k * tau / lobes
        up = (0.42, -0.24, 0.12)[k % 3]
        ball((0.62 * r * cos(a), up * r, 0.62 * r * sin(a)), r * (0.58, 0.64, 0.52)[k % 3], max(8, n - 3))


def between(a, b, t=0.62):
    return rgb(a) * (1 - t) + rgb(b) * t


def puffs(m, name, count, period, origin, path, size, draw, n=12):
    """Separate parts that are each born small, drift along a path and vanish, in turn.

    path(t, i) gives metres from the origin and size(t, i) a scale, for t from 0 to 1.
    draw(m, i) adds the part around its own centre. Returns tracks for one looping clip.
    At rest the parts are already spread along the path.
    """
    tracks, eps = {}, period * 0.003
    for i in range(count):
        start = (i + 0.5) / count
        p0, s0 = V(*path(start, i)), max(size(start, i), 1e-3)
        label = f"{name} {i + 1}"
        with m.joint(label, V(*origin) + p0):
            with m.at(V(*origin) + p0, scale=s0):
                draw(m, i)
        keys = {round(period * k / n, 5): (k / n + start) % 1 for k in range(n + 1)}
        # Hop back to the start while the part is too small to see.
        birth = (1 - start) * period
        keys = {t: v for t, v in keys.items() if abs(t - birth) > 2 * eps}
        keys[round(birth - eps, 5)], keys[round(birth + eps, 5)] = 1.0, 0.0
        at = sorted(keys)
        tracks[label] = {
            "translation": [(t, *(V(*path(keys[t], i)) - p0)) for t in at],
            "scale": [(t, *([max(size(keys[t], i), 1e-3) / s0] * 3)) for t in at],
        }
    return tracks


def dance(name, period, seed, tall=0.2, wide=0.08, sway=7, n=12):
    """Keys for a flame that stretches and leans about its foot."""
    rng = Random(seed)
    size = [(1 + rng.uniform(-wide, wide), 1 + rng.uniform(-tall, tall), 1 + rng.uniform(-wide, wide)) for _ in range(n)]
    lean = [(rng.uniform(-sway, sway), rng.uniform(-sway, sway)) for _ in range(n)]
    return {name: {"scale": [(period * i / n, *size[i % n]) for i in range(n + 1)], "rotation": [(period * i / n, 0, *lean[i % n]) for i in range(n + 1)]}}


def hop(origin, out, height):
    """A path that leaps from the origin and lands `out` away."""
    return lambda t: V(*origin) + V(*out) * t + V(0, height * 4 * t * (1 - t), 0)


# Fire

LICK = np.array([(0, 0.0), (0.56, 0.02), (0.9, 0.1), (1.0, 0.23), (0.9, 0.38), (0.66, 0.55), (0.4, 0.72), (0.17, 0.88), (0, 1.0)])
HOT = ((0, "fff0a8"), (0.22, "ffd04a"), (0.5, "ff9a2c"), (0.78, "f7611f"), (1, "e03a1c"))
WARM = ((0, "fffbe0"), (0.3, "ffeb94"), (0.65, "ffc94a"), (1, "ff9a2c"))


def lick(m, h, r, bend, stops=HOT, n=9):
    """One tongue of flame about its foot, bright at the base and red at the tip."""
    dx, dz = bend

    def shape(a, q, y):
        t = y / h
        s = t**1.5 * np.sin(2.6 * t + 0.4)
        return q * np.sin(a) + dx * h * s, y, q * np.cos(a) + dz * h * s

    m.lathe(LICK * (r, h), n, lambda s: ramp(s.y / h + 0.05 * np.sin(3 * s.a), *stops), shape=shape, mat="glow", density=0.6)


def fire(m, licks, period=1.2, seed=0):
    tracks = {}
    for i, (x, z, h, r, stops) in enumerate(licks):
        name = f"Flame {i + 1}"
        a = i * 2.4 + seed
        with m.joint(name, (x, 0, z)):
            with m.at((x, 0, z)):
                lick(m, h, r, (0.16 * sin(a), 0.16 * cos(a)), stops)
        tracks.update(dance(name, period, seed * 17 + i))
    return tracks


def ember(m, i, r=0.0085):
    m.lathe([(0, -r), (r, 0), (0, r)], 6, ("ffd35c", "ff8f2e", "fff0a0")[i % 3], mat="glow", density=0.4)


@entry("cook-fire", "Kitchen fire", (20, 14), small="Flames for a pan or a single plate, 0.36 m across, in a 1.2 second loop.", spreading="Flames, sparks and dark smoke that cover a 1 m tile, in a 2.4 second loop.")
def kitchen_fire(state):
    m = Piece(256, ao=0, mat="glow", rough={"haze-alpha": 0.84})
    if state == "small":
        licks = [(0, 0, 0.36, 0.088, HOT), (-0.085, 0.035, 0.25, 0.066, HOT), (0.09, 0.02, 0.27, 0.068, HOT), (0.01, -0.085, 0.29, 0.066, HOT), (-0.045, 0.1, 0.16, 0.05, WARM), (0.062, 0.1, 0.18, 0.052, WARM), (-0.11, -0.06, 0.17, 0.046, WARM)]
        tracks = fire(m, licks, 1.2, 2)
        tracks.update(puffs(m, "Spark", 5, 1.2, (0, 0.2, 0), lambda t, i: (0.1 * sin(i * 2.4) + 0.03 * sin(7 * t + i), 0.36 * t, 0.1 * cos(i * 2.4)), lambda t, i: ease(0, 0.12, t) * ease(1, 0.55, t), ember, n=6))
        m.clip("Burn", tracks)
        return m
    rng = Random(4)
    licks = [(0, -0.05, 0.66, 0.15, HOT), (-0.24, -0.12, 0.5, 0.12, HOT), (0.25, -0.1, 0.54, 0.125, HOT), (-0.1, 0.17, 0.42, 0.11, HOT), (0.16, 0.18, 0.44, 0.11, HOT), (0.03, -0.32, 0.46, 0.11, HOT)]
    for i in range(10):
        a = i * tau / 10 + 0.2
        r = 0.37 + 0.035 * (i % 2)
        licks.append((r * sin(a), r * cos(a), rng.uniform(0.2, 0.3), rng.uniform(0.066, 0.082), WARM if i % 2 else HOT))
    tracks = {}
    base = fire(m, licks, 1.2, 5)
    for name, paths in base.items():
        # Two turns of the flicker fill one turn of the smoke.
        tracks[name] = {k: [*v[:-1], *[(q[0] + 1.2, *q[1:]) for q in v]] for k, v in paths.items()}
    tracks.update(puffs(m, "Spark", 9, 2.4, (0, 0.34, 0), lambda t, i: (0.3 * sin(i * 2.4) * (0.6 + 0.6 * t) + 0.04 * sin(9 * t + i), 0.85 * t, 0.3 * cos(i * 2.4) * (0.6 + 0.6 * t)), lambda t, i: 1.5 * ease(0, 0.1, t) * ease(1, 0.6, t), ember, n=8))
    tracks.update(puffs(m, "Smoke", 4, 2.4, (0, 0.62, -0.05), lambda t, i: (0.1 * sin(i * 2.1) + 0.1 * t * sin(i * 3.7), 0.72 * t, 0.08 * cos(i * 2.1)), lambda t, i: (0.5 + 0.9 * t) * ease(0, 0.2, t) * ease(1, 0.6, t), lambda m, i: puff_ball(m, i, 0.125, "4b464e", "9a949c", n=9, lobes=2), n=8))
    m.clip("Burn", tracks)
    return m


@entry("cook-sizzle", "Sizzling fat", (20, 36), "Drops of hot fat jump from a ring 0.4 m across, with wisps of steam. Set the pivot on the floor of the pan. The clip loops every second.")
def sizzle():
    m = Piece(256, ao=0, mat="gloss")

    def drop(m, i):
        r = (0.0125, 0.0095, 0.015)[i % 3]
        m.lathe(curve(np.array([(0, -1), (0.8, -0.6), (0.98, 0.0), (0.5, 0.85), (0, 1.5)]) * r, 2), 9, lambda s: ramp(s.n[:, 1], (-1, "d98a1e"), (0.1, "f7bd3e"), (0.8, "fff0b0")), density=0.5)

    def path(t, i):
        a = i * 2.39996
        r0 = 0.1 + 0.07 * (i % 3) / 2
        return hop((r0 * sin(a), 0.006, r0 * cos(a)), (0.08 * sin(a + 0.5), 0.0, 0.08 * cos(a + 0.5)), 0.075 + 0.05 * ((i * 7) % 5) / 4)(t)

    tracks = puffs(m, "Drop", 14, 1.0, (0, 0, 0), path, lambda t, i: ease(0, 0.08, t) * ease(1, 0.88, t), drop, n=8)
    tracks.update(puffs(m, "Wisp", 5, 1.0, (0, 0.03, 0), lambda t, i: (0.11 * sin(i * 2.4), 0.16 * t, 0.11 * cos(i * 2.4)), lambda t, i: (0.4 + 0.8 * t) * ease(0, 0.2, t) * ease(1, 0.5, t), lambda m, i: puff_ball(m, i, 0.034, "e3ddd2", "ffffff", 10, lobes=0), n=6))
    m.clip("Sizzle", tracks)
    return m


# Steam and smoke


@entry("cook-smoke-puff", "Burnt smoke", (20, 10), "Dark puffs that swell and rise 0.9 m from burnt food in a three second loop.")
def smoke_puff():
    m = Piece(256, ao=0, mat="haze", rough={"haze-alpha": 0.86})
    path = lambda t, i: (0.05 * sin(4.4 * t + i * 1.9) + 0.07 * t, 0.06 + 0.78 * t, 0.05 * cos(3.6 * t + i * 2.3))  # noqa: E731
    m.clip("Smoke", puffs(m, "Puff", 7, 3.0, (0, 0, 0), path, lambda t, i: (0.45 + 0.85 * t) * ease(0, 0.12, t) * ease(1, 0.7, t), lambda m, i: puff_ball(m, i, 0.1, "4a464f", "a09aa2", 11), n=10))
    return m


@entry("cook-steam", "Rising steam", (16, 8), "Curling white wisps for soup, coffee or a pan, 0.4 m tall in a 2.4 second loop.")
def rising_steam():
    m = Piece(256, ao=0, mat="haze", rough={"haze-alpha": 0.55})

    def wisp(m, i):
        k = 1 if i % 2 else -1
        path = [(0, -0.09, 0), (0.02 * k, -0.045, 0.004), (-0.006 * k, 0.0, 0), (-0.02 * k, 0.045, -0.004), (0.006 * k, 0.095, 0)]
        m.tube(path, [0.003, 0.015, 0.021, 0.015, 0.003], lambda s: ramp(s.n[:, 1], (-1, "d7dfe6"), (0.6, "ffffff")), 10, steps=4, squash=0.6)

    path = lambda t, i: (0.075 * (i % 3 - 1) + 0.014 * sin(tau * t + i), 0.08 + 0.26 * t, 0.045 * ((i * 2) % 3 - 1))  # noqa: E731
    m.clip("Steam", puffs(m, "Wisp", 6, 2.4, (0, 0, 0), path, lambda t, i: (0.75 + 0.45 * t) * sin(pi * t) ** 0.6 if 0 < t < 1 else 0, wisp, n=10))
    return m


@entry("cook-dust-puff", "Footstep dust", (20, 24), "Five small puffs kicked outwards along the floor in a 0.6 second loop.")
def dust_puff():
    m = Piece(256, ao=0, mat="haze", rough={"haze-alpha": 0.86})

    def path(t, i):
        a = i * tau / 5 + 0.3
        r = 0.05 + 0.13 * t**0.6
        return r * sin(a), 0.028 + 0.055 * t * (1 if i % 2 else 0.6), r * cos(a)

    tracks = burst(m, "Puff", 5, 0.6, path, lambda t, i: (0.6 + 0.6 * t) * ease(0, 0.16, t) * ease(1, 0.45, t), lambda m, i: puff_ball(m, i, 0.046, "cdbd9e", "fbf3e2"), show=0.4)
    m.clip("Puff", tracks)
    return m


def burst(m, name, count, period, path, size, draw, show=0.4, turn=None, n=10):
    """Parts that all leave together and are gone by the end. show is the moment they rest at."""
    tracks = {}
    for i in range(count):
        p0, s0 = V(*path(show, i)), max(size(show, i), 1e-3)
        label = f"{name} {i + 1}"
        with m.joint(label, p0):
            with m.at(p0, scale=s0):
                draw(m, i)
        at = np.linspace(0, 1, n + 1)
        tracks[label] = {"translation": [(period * t, *(V(*path(t, i)) - p0)) for t in at], "scale": [(period * t, *([max(size(t, i), 1e-3) / s0] * 3)) for t in at]}
    return tracks


# Water


@entry("cook-soap-bubbles", "Soap bubbles", (18, 12), "Clear bubbles drift 0.6 m up from a sink or bucket in a three second loop.")
def soap_bubbles():
    m = Piece(256, ao=0, mat="glass", rough={"glass-alpha": 0.5})

    def film(s):
        a = np.arctan2(s.m[:, 0], s.m[:, 2])
        c = ramp(0.5 + 0.5 * np.sin(2 * a + 4 * s.m[:, 1]), (0, "b4deec"), (0.5, "e0f3f4"), (1, "efcfe2"))
        glint = np.hypot(np.remainder(a + 0.75 + pi, tau) - pi, 1.5 * (s.m[:, 1] - 0.5))
        low = np.hypot(np.remainder(a - 2.3 + pi, tau) - pi, 1.8 * (s.m[:, 1] + 0.5))
        return lay(lay(c, "ffffff", ease(0.42, 0.3, glint)), "ffffff", 0.8 * ease(0.3, 0.15, low))

    def bubble(m, i):
        r = (0.05, 0.03, 0.04, 0.024)[i % 4]
        t = np.linspace(-pi / 2, pi / 2, 9)
        m.lathe(np.column_stack((np.cos(t), np.sin(t))) * r, 15, film, crease=90, density=1.4)

    path = lambda t, i: (0.17 * sin(i * 2.4) + 0.045 * sin(tau * t + i), 0.03 + 0.55 * t**0.9 * (0.7 + 0.3 * ((i * 5) % 4) / 3), 0.13 * cos(i * 2.4) + 0.03 * cos(tau * t + 2 * i))  # noqa: E731
    # Bubbles swell quickly, float, then pop.
    m.clip("Float", puffs(m, "Bubble", 12, 3.0, (0, 0, 0), path, lambda t, i: ease(0, 0.12, t) * (1 + 0.25 * ease(0.94, 0.985, t)) * ease(1, 0.985, t), bubble, n=12))
    return m


@entry("cook-splash", "Water splash", (20, 20), "Ten drops leap from a widening ring in a 0.8 second loop.")
def splash():
    m = Piece(256, ao=0, mat="gloss", rough={"gloss": 0.16})
    blue = lambda s: ramp(s.n[:, 1], (-1, "4f9fc0"), (0.1, "8fd0e2"), (0.8, "eafafb"))  # noqa: E731

    def drop(m, i):
        r = (0.022, 0.015, 0.018)[i % 3]
        m.lathe(curve(np.array([(0, -1), (0.72, -0.7), (1.0, 0.0), (0.5, 0.85), (0, 1.65)]) * r, 2), 11, blue, density=0.7)

    def path(t, i):
        a = i * tau / 10 + 0.25 * (i % 2)
        far = 0.16 + 0.05 * (i % 2)
        return hop((0.05 * sin(a), 0.012, 0.05 * cos(a)), (far * sin(a), 0, far * cos(a)), 0.2 + 0.1 * (i % 2))(t)

    tracks = burst(m, "Drop", 10, 0.8, path, lambda t, i: ease(0, 0.1, t) * ease(1, 0.86, t), drop, show=0.42)
    with m.joint("Ring", (0, 0, 0)):
        m.lathe([(0.115, 0.001), (0.148, 0.0015), (0.143, 0.009), (0.13, 0.012), (0.12, 0.008), (0.115, 0.001)], 32, blue, density=0.6)
    tracks["Ring"] = {"scale": [(0.8 * t, max(0.02, 0.25 + 1.5 * t), max(0.02, 1.7 * (1 - t) ** 1.2), max(0.02, 0.25 + 1.5 * t)) for t in np.linspace(0, 1, 11)]}
    m.clip("Splash", tracks)
    return m


# Sparkles and feedback


@entry("cook-clean-sparkle", "Clean sparkle", (10, 8), "Seven four-pointed glints twinkle over clean plates or a new purchase in a 1.8 second loop. They face +Z.")
def clean_sparkle():
    m = Piece(256, ao=0, mat="glow")
    spots = [(0, 0.24, 0.05, 0.085), (-0.17, 0.33, 0.0, 0.05), (0.18, 0.36, -0.03, 0.06), (-0.2, 0.12, 0.05, 0.055), (0.2, 0.14, 0.05, 0.045), (0.05, 0.42, 0.0, 0.038), (-0.05, 0.08, 0.1, 0.036)]
    tracks, q, n = {}, 1.8, 18
    for i, (x, y, z, r) in enumerate(spots):
        a = np.arange(16) * tau / 16
        k = np.where(np.arange(16) % 4 == 0, 1.0, np.where(np.arange(16) % 4 == 2, 0.2, 0.34))
        name = f"Glint {i + 1}"
        start = i * 0.37 % 1

        def bright(s, r=r):
            return ramp(np.hypot(s.x, s.z) / r, (0, "ffffff"), (0.25, "fffbe6"), (0.6, "ffe99a"), (1, "ffc94a"))

        with m.joint(name, (x, y, z)):
            with m.at((x, y, z), FACING):
                o = np.column_stack((r * k * np.sin(a), r * k * np.cos(a)))
                for side in (1, -1):
                    P = np.array([np.column_stack((o[:, 0] * f, np.full(16, side * h * r), -o[:, 1] * f)) for f, h in ((1, 0), (0.42, 0.075), (0, 0.13))])
                    m.grid(np.concatenate((P, P[:, :1]), 1)[:, ::side], bright, planar=True, crease=30, flip=True)
        size = [max(0.02, max(0.0, sin(tau * (j / n + start))) ** 1.3 * 1.15) for j in range(n)]
        tracks[name] = {"scale": [(q * j / n, *([size[j % n]] * 3)) for j in range(n + 1)], "rotation": [(q * j / n, 0, 0, 90 * j / n) for j in range(n + 1)]}
    m.clip("Twinkle", tracks)
    return m


@entry("cook-chop-burst", "Chop burst", (12, 30), "Eight short strokes burst from the board on each chop. The clip lasts 0.4 seconds.")
def chop_burst():
    m = Piece(256, ao=0, mat="glow")
    tones = ("fff4c4", "ffd35c")

    def stroke(m, i):
        a, up = i * tau / 8, 24 + 16 * (i % 2)
        long = 0.075 if i % 2 else 0.055
        with m.at((0, 0, 0), spin(np.degrees(a)) @ spin(pitch=-up)):
            m.tube([(0, 0, -long / 2), (0, 0, long * 0.1), (0, 0, long / 2)], [0.0035, 0.0105, 0.0045], lambda s: lay(s.fill(tones[i % 2]), "ff9a2c", 0.6 * ease(0.35, 0.0, s.v)), 7, steps=2)

    def path(t, i):
        a, up = i * tau / 8, np.radians(24 + 16 * (i % 2))
        r = 0.05 + 0.13 * (1 - (1 - t) ** 2)
        return r * sin(a) * cos(up), 0.012 + r * sin(up), r * cos(a) * cos(up)

    m.clip("Chop", burst(m, "Stroke", 8, 0.4, path, lambda t, i: 1.15 * ease(0, 0.22, t) * ease(1, 0.45, t), stroke, show=0.4))
    return m


@entry("cook-stink-flies", "Flies and stink", (18, 10), "Four flies circle three green wafts of smell. Put the pivot on a full bin or bad food. The clip loops every three seconds.")
def stink_flies():
    m = Piece(256, ao=0, mat="satin")
    tracks = {}

    def waft(m, i):
        k = 1 if i % 2 else -1
        t = np.linspace(0, 1, 19)
        path = np.column_stack((0.026 * k * np.sin(tau * 1.25 * t), -0.1 + 0.2 * t, 0 * t))
        m.tube(path, 0.0135 * np.sin(pi * np.linspace(0.06, 0.95, 19)) ** 0.7, lambda s: ramp(s.v, (0, "6d8f2e"), (0.6, "a5bf45"), (1, "cfdc78")), 7, smooth=False, squash=0.6, mat="haze")

    tracks.update(puffs(m, "Waft", 3, 3.0, (0, 0, 0), lambda t, i: (0.12 * (i - 1), 0.12 + 0.2 * t, 0.03 * (i % 2)), lambda t, i: 1.15 * (sin(pi * t) ** 0.6 if 0 < t < 1 else 0), waft, n=10))

    def fly(m):
        m.lathe(curve([(0, -0.021), (0.0085, -0.017), (0.0125, -0.004), (0.0105, 0.008), (0.0085, 0.012)], 2), 11, lambda s: lay(s.fill("3a3a48"), "6f7f8f", 0.6 * ease(0.2, 1, s.n[:, 1])), R=FACING, mat="gloss")
        m.lathe([(0.0085, 0.01), (0.0105, 0.016), (0.0085, 0.023), (0, 0.025)], 11, "2b2a35", R=FACING, mat="gloss")
        for k in (-1, 1):
            m.lathe([(0, -0.0045), (0.0045, 0), (0, 0.0045)], 6, "c23a32", at=(0.0075 * k, 0.004, 0.019), mat="gloss", density=0.4)
            leaf(m, 0.034, 0.018, "eaf3f6", curl=-0.2, cup=0.1, tip=1.4, rows=3, cols=2, at=(0.004 * k, 0.009, 0.004), R=spin(180 - 48 * k, -22), mat="haze", density=0.5)

    n = 24
    for i in range(4):
        name = f"Fly {i + 1}"
        r, h, w, f = 0.13 + 0.035 * i, 0.2 + 0.075 * i, (1, 2, 1, 2)[i], i * 1.7
        turn = 1 if i % 2 else -1

        def path(t, r=r, h=h, w=w, f=f, turn=turn):
            a = f + turn * tau * w * t
            return V(r * sin(a), h + 0.035 * sin(tau * (w + 1) * t + f), r * 0.75 * cos(a) + 0.03 * sin(tau * 2 * t + f))

        p0 = path(0)
        with m.joint(name, p0):
            with m.at(p0, scale=1.5):
                fly(m)
        keys, spin_, last = [], [], None
        for j in range(n + 1):
            t = j / n
            d = path(t + 0.004) - path(t - 0.004)
            yaw = np.degrees(np.arctan2(d[0], d[2]))
            if last is not None:
                yaw = last + (yaw - last + 180) % 360 - 180
            last = yaw
            keys.append((3.0 * t, *(path(t) - p0)))
            spin_.append((3.0 * t, yaw, 0, 12 * turn))
        tracks[name] = {"translation": keys, "rotation": spin_}
    m.clip("Buzz", tracks)
    return m


@entry("cook-mood-icon", "Mood icon", (14, 6), happy="A smiling yellow face, 0.26 m across, bobbing above the pivot. It faces +Z.", impatient="An orange face with a flat mouth and a bead of sweat.", angry="A red face with heavy brows and two puffs of steam.", love="A pink heart that beats.")
def mood_icon(state):
    m = Piece(512, ao=0.02, mat="gloss")
    cy, r, t = 0.15, 0.13, 0.036

    def draw():
        if state == "love":
            q = np.linspace(0, tau, 45)[:-1]
            o = np.column_stack((16 * np.sin(q) ** 3, 13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q) + 2.5)) * 0.0079

            def rosy(s):
                c = ramp(s.m[:, 1], (-1, "b52a55"), (0.0, "dd4570"), (0.6, "f06a88"), (1, "f6839b"))
                return lay(c, "ffe3e8", 0.9 * ease(0.028, 0.018, np.hypot((s.x + 0.062) * 1.0, (-s.z - 0.055) * 0.72)) * (s.m[:, 1] > 0))

            with m.at((0, cy, 0), FACING):
                for side in (1, -1):
                    P = np.array([np.column_stack((o[:, 0] * k, np.full(len(o), side * h), -o[:, 1] * k)) for k, h in ((1, 0), (0.985, 0.016), (0.9, 0.034), (0.7, 0.05), (0.38, 0.06), (0, 0.063))])
                    m.grid(np.concatenate((P, P[:, :1]), 1), rosy, planar=True, crease=80, flip=side < 0)
            return
        base, lit, dark = {"happy": ("f8c630", "ffe27a", "d9921c"), "impatient": ("f29a34", "ffc36a", "c86a1c"), "angry": ("d93a2e", "f2705c", "9c1f22")}[state]
        art = Art(0.3, 0.3, 1200)
        ink = "3a2028"
        if state == "happy":
            for k in (-1, 1):
                art.oval(k * 0.043, 0.026, 0.0145, 0.022, ink).oval(k * 0.043 - 0.004, 0.034, 0.005, 0.0065, "ffffff").oval(k * 0.078, -0.016, 0.018, 0.0115, "f08a4a")
            mouth = [(0.058 * cos(q), -0.012 + 0.056 * sin(q)) for q in np.linspace(pi, tau, 20)]
            art.poly(mouth, ink).poly([(0.034 * cos(q), -0.052 + 0.02 * sin(q)) for q in np.linspace(0, tau, 20)], "e0584c").rect(0, -0.018, 0.09, 0.012, "fffaf0", 0.005)
        elif state == "impatient":
            for k in (-1, 1):
                art.oval(k * 0.043, 0.02, 0.0145, 0.019, ink).oval(k * 0.043 - 0.004, 0.026, 0.0048, 0.006, "ffffff").line([(k * 0.027, 0.051), (k * 0.062, 0.057)], ink, 0.0095)
            art.line([(-0.036, -0.042), (-0.012, -0.036), (0.012, -0.046), (0.036, -0.038)], ink, 0.0105)
        else:
            for k in (-1, 1):
                art.oval(k * 0.044, 0.012, 0.0155, 0.0195, ink).oval(k * 0.044 - 0.004, 0.018, 0.005, 0.006, "ffffff").line([(k * 0.016, 0.032), (k * 0.07, 0.058)], ink, 0.0145)
            art.poly([(0.046 * cos(q), -0.062 + 0.04 * sin(q)) for q in np.linspace(0, pi, 18)], ink).rect(0, -0.055, 0.066, 0.011, "fffaf0", 0.004)

        def face(s):
            c = ramp(s.m[:, 1], (-1, dark), (0.0, base), (1, base))
            c = lay(c, lit, 0.7 * ease(0.03, 0.105, -s.z - 0.3 * s.x) * (s.m[:, 1] > 0.1))
            c = lay(c, "ffffff", 0.75 * ease(0.02, 0.01, np.hypot(s.x + 0.066, (-s.z - 0.078) * 1.5)) * (s.m[:, 1] > 0))
            return np.where((s.m[:, 1] > 0.25)[:, None], art.over(c, s.x, -s.z), c)

        with m.at((0, cy, 0), FACING):
            m.lathe([(0, -t), (r * 0.6, -t * 0.94), (r * 0.88, -t * 0.62), (r, 0), (r * 0.88, t * 0.62), (r * 0.6, t * 0.94), (0, t * 1.06)], 38, face, crease=80, density=1.2)
        if state == "impatient":
            m.lathe(curve(np.array([(0, -1), (0.72, -0.7), (1.0, 0.0), (0.5, 0.85), (0, 1.7)]) * 0.021, 3), 16, lambda s: ramp(s.n[:, 1], (-1, "4f9fc0"), (0.2, "9ad6e8"), (0.9, "f2fcfc")), at=(0.112, cy + 0.075, 0.022), R=spin(roll=-16), density=0.8)

    tracks = {}
    with m.joint("Mood", (0, cy, 0)):
        draw()
    if state == "love":
        tracks["Mood"] = {"scale": [(t_, k, k, k) for t_, k in ((0, 1), (0.12, 1.16), (0.24, 0.98), (0.36, 1.1), (0.52, 1), (1.0, 1))]}
        m.clip("Beat", tracks)
        return m
    q, n = (0.6, 12) if state == "angry" else (1.2, 12)
    if state == "angry":
        tracks["Mood"] = {"rotation": [(q * i / n, 0, 0, 5 * (-1) ** i if 0 < i < n else 0) for i in range(n + 1)]}
        for k, side in (("Left", -1), ("Right", 1)):
            tracks.update(puffs(m, f"{k} steam", 2, q, (0.115 * side, cy + 0.07, 0), lambda t, i, side=side: (0.07 * t * side, 0.075 * t, 0), lambda t, i: (0.6 + 0.6 * t) * ease(0, 0.2, t) * ease(1, 0.6, t), lambda m, i: puff_ball(m, i, 0.034, "d5dbe2", "ffffff", 11), n=6))
        m.clip("Fume", tracks)
        return m
    amount, tilt = (0.016, 5) if state == "happy" else (0.006, 9)
    tracks["Mood"] = {"translation": [(q * i / n, 0, amount * sin(tau * i / n), 0) for i in range(n + 1)], "rotation": [(q * i / n, 0, 0, tilt * sin(tau * i / n + 0.8)) for i in range(n + 1)]}
    m.clip("Bob" if state == "happy" else "Fidget", tracks)
    return m

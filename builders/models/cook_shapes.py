"""Slices, heaps and leaves shared by the food in the cooking game set."""

from random import Random

from handpaint import (
    V,
    X,
    Y,
    cos,
    curve,
    ease,
    lay,
    noise,
    np,
    pi,
    ramp,
    rgb,
    rot,
    shade,
    sin,
    spin,
    tau,
    unit,
)


def tone(c, k):
    return np.clip(shade(rgb(c), k), 0, 255)


def skin(low, mid, top, height, *, mottle=0.05, freq=12, seed=0, blush=None, amount=0.3):
    """Fruit skin: dark underneath, lit on top, with an optional patchy blush."""

    def paint(s):
        c = ramp(s.y / height, (0, low), (0.35, mid), (0.95, top))
        c = shade(c, mottle * noise(s.p, freq, seed))
        return lay(c, blush, amount * ease(0.1, 0.8, noise(s.p, freq * 0.45, seed + 2))) if blush else c

    return paint


def cut(R, core, flesh, rim, rind, *, rind_at=0.94, seed=0):
    """A plain round slice: rings of colour from the core out to the rind."""

    def paint(s):
        r = s.r / R
        c = ramp(r, (0, core), (0.45, flesh), (rind_at - 0.06, rim), (rind_at, rind), (1.05, tone(rind, -0.12)))
        side = np.abs(s.m[:, 1]) < 0.5
        c = np.where(side[:, None], shade(s.fill(rind), 0.06 * noise(s.p, 30, seed)), c)
        return shade(c, 0.04 * noise(s.p, 26, seed + 1))

    return paint


def disc(m, R, t, paint, *, n=20, b=None, at=(0, 0, 0), turn=None, shape=None, **kw):
    """A round slice lying at `at`."""
    b = min(t * 0.4, 0.006) if b is None else b
    m.lathe([(0, 0), (R - b, 0), (R, b), (R, t - b), (R - b, t), (0, t)], n, paint, at=at, R=turn, shape=shape, **kw)


def fan(m, part, count, offset, *, lift=0.004, lean=6, seed=0, turn=0.0, scale=(1, 1)):
    """Overlapping slices around a centre, each leaning on the last."""
    rng = Random(seed)
    for i in range(count):
        a = turn + i * tau / count
        d = V(sin(a), 0, cos(a))
        R = rot(-lean, unit(np.cross(Y, d))) @ rot(rng.uniform(0, 360), Y)
        m.place(part, d * offset + Y * (lift * i + 0.5 * lift), R, rng.uniform(*scale))


def heap(m, parts, count, R, H, *, seed=0, under=None, tumble=180, size=0.04, scale=(0.9, 1.1), tints=0.07, squash=1.0):
    """Pieces piled over a mound of radius R and height H, the lower ones in shade.

    under paints the hidden middle. Pass the pieces' own colour, a shade darker.
    """
    rng = Random(seed)
    parts = parts if isinstance(parts, list) else [parts]
    if under is not None:
        base = under if callable(under) else lambda s: shade(s.fill(under), 0.16 * noise(s.p, 52, seed + 3) - 0.12)
        lump = lambda a, r, y: (r * np.sin(a) * (1 + 0.06 * np.sin(5 * a)), y + 0.006 * np.sin(4 * a + 60 * r) * (r > 1e-6), r * np.cos(a) * squash * (1 + 0.06 * np.sin(5 * a)))  # noqa: E731
        m.lathe(curve([(0.8 * R, 0), (0.77 * R, 0.2 * H), (0.55 * R, 0.6 * H), (0.28 * R, 0.8 * H), (0, 0.84 * H)], 2), 15, base, density=0.6, shape=lump, mat="matt")
    for i in range(count):
        q = (i + 0.35) / count
        r, a = R * q**0.5 * 0.97, i * 2.39996 + rng.uniform(-0.2, 0.2)
        k = rng.uniform(*scale)
        rest = size * k * 0.42
        y = max(H * (1 - (r / R) ** 2) ** 0.85 - 0.2 * size, 0) + rest
        out = V(sin(a), 0, cos(a))
        lean = np.degrees(np.arctan2(1.6 * H * r / R**2, 1)) * (0.9 if r < 0.85 * R else 0.35)
        T = rot(lean, unit(np.cross(Y, out))) if r > 1e-4 else np.eye(3)
        t = (0.8 + 0.2 * min(1, y / (0.55 * H + 1e-9))) * (1 + rng.uniform(-tints, tints * 0.4))
        m.place(parts[i % len(parts)], (r * sin(a), y, r * cos(a) * squash), T @ spin(rng.uniform(0, 360), rng.uniform(-tumble, tumble), rng.uniform(-tumble, tumble)), k, tint=np.full(3, 255.0) * min(t, 1.0))


def wedge(m, profile, half, peel, face, *, at=(0, 0, 0), R=None, n=6, pith=0.0, mat="gloss"):
    """A wedge cut from a turned fruit. It rests on its skin with both cut faces up.

    The fruit's axis lies along Z. half is half the wedge's angle.
    """
    p = np.asarray(profile, float)
    with m.at(at, np.eye(3) if R is None else R):
        with m.at((0, p[:, 0].max(), 0), spin(pitch=90)):
            m.lathe(p, n, peel, arc=(-half, half), mat=mat)
            for s in (-1, 1):
                rows = [[(r * k * sin(s * half), y, r * k * cos(half)) for k in (pith, 0.5 + pith / 2, 1.0)] for r, y in p]
                m.grid(np.array(rows), face, flip=s > 0)


def chunk(m, size, flesh, rind=None, *, b=0.005, side=1, seed=0):
    """A diced piece about its own centre, with skin on its local +Y or -Y face."""
    w, h, d = size

    def paint(s):
        c = flesh(s) if callable(flesh) else shade(s.fill(flesh), 0.06 * noise(s.p, 40, seed))
        if rind is not None:
            c = lay(c, rind, ease(0.5, 0.75, side * s.m[:, 1]))
        return lay(c, "fff6e0", 0.22 * ease(0.006, 0.001, s.edge))

    m.box((0, -h / 2, 0), size, paint, b)


def leaf(m, length, width, paint, *, curl=0.25, cup=0.2, tip=0.55, rows=6, cols=4, wave=0.0, waves=5, at=(0, 0, 0), R=None, thick=0.0, mat=None, density=1.0):
    """A leaf growing from the origin towards +Z. Positive curl bends the tip down."""
    v, u = np.linspace(0, 1, rows + 1), np.linspace(-1, 1, cols + 1)
    half = width / 2 * np.clip(np.sin(pi * np.clip(v, 0.02, 0.985) ** tip) ** 0.8, 0.02, 1)
    P = np.zeros((rows + 1, cols + 1, 3))
    for i, t in enumerate(v):
        bend = curl * t * t * length
        edge = np.abs(u) ** 2
        P[i, :, 0] = u * half[i]
        P[i, :, 1] = -bend + cup * edge * half[i] + wave * np.sin(waves * pi * t + (u > 0) * 1.3) * edge
        P[i, :, 2] = length * t * (1 - 0.15 * curl * t)
    with m.at(at, R):
        kw = {"mat": mat} if mat else {}
        m.sheet_of(P, paint, thick, density=density, **kw)


def leafy(dark, mid, lit, length, width, veins=5):
    """Leaf paint with a pale midrib and angled veins."""

    def paint(s):
        t, u = np.clip(s.z / length, 0, 1), np.abs(s.x) / (width / 2)
        c = lay(s.fill(mid), dark, 0.6 * ease(0.35, 1.0, u) + 0.3 * ease(0.6, 0, t))
        c = shade(c, 0.07 * noise(s.p, 30, 2))
        side = np.abs(((t * veins - u * 0.7) % 1) - 0.5)
        c = lay(c, lit, 0.55 * ease(0.44, 0.5, side) * ease(1.0, 0.6, u))
        return lay(c, lit, 0.9 * ease(0.09, 0.03, u) * ease(1, 0.8, t))

    return paint


def ruffle(m, R, paint, *, depth=0.02, waves=7, n=70, rows=(0.0, 0.3, 0.56, 0.76, 0.9, 1.0), y=0.01, seed=0, droop=0.0, squash=1.0, density=1.0):
    """A frilled round leaf lying flat, painted on both sides."""
    rng = Random(seed)
    f = [rng.uniform(0, tau) for _ in range(3)]
    a = np.linspace(0, tau, n + 1)
    q = np.array(rows)[:, None]
    k = 1 + 0.05 * np.cos(3 * a + f[0]) + 0.035 * np.cos(5 * a + f[1])
    r = R * q * k
    h = y + depth * q**2.4 * (np.sin(waves * a + f[2]) + 0.4 * np.sin((2 * waves + 1) * a)) * 0.7 - droop * q**3
    P = np.stack((r * np.sin(a), np.broadcast_to(h, r.shape), r * np.cos(a) * squash), -1)
    P[:, -1] = P[:, 0]
    m.grid(P, paint, planar=True, mat="leaf", crease=80, density=density, flip=True)


def flame(m, h=0.1, r=0.03, *, blue=0.0, n=8, at=(0, 0, 0), lean=0.0, R=None):
    """One lick of fire. blue is how far up the gas-blue base reaches."""
    prof = np.array([(0, 0.0), (0.62, 0.05), (1.0, 0.24), (0.86, 0.46), (0.5, 0.7), (0.2, 0.88), (0, 1.0)])
    warm = (0.0, "ff7a1f"), (0.3, "ff9a2e"), (0.6, "ffc64a"), (0.85, "ffe58a"), (1.0, "fff6c8")
    cold = (0.0, "2b6fe0"), (0.35, "3f8df2"), (0.7, "8fc4ff"), (1.0, "e8f5ff")

    def paint(s):
        t = np.clip(s.y / h, 0, 1)
        return ramp(t, *warm) * (1 - blue) + ramp(t, *cold) * blue if blue in (0, 1) else lay(ramp(t, *warm), "3f8df2", ease(blue, blue * 0.4, t))

    m.lathe(prof * (r, h), n, paint, at=at, R=R, mat="glow", density=0.7, shape=lambda a, q, y: (q * np.sin(a) + lean * h * (y / h) ** 2, y, q * np.cos(a)))


def flicker(name, period=1.2, n=12, seed=0, tall=0.16, wide=0.07):
    """Scale keys for a dancing flame."""
    rng = Random(seed)
    rows = [(1 + rng.uniform(-wide, wide), 1 + rng.uniform(-tall, tall), 1 + rng.uniform(-wide, wide)) for _ in range(n)]
    return {name: {"scale": [(period * i / n, *rows[i % n]) for i in range(n + 1)]}}


__all__ = ["Random", "V", "X", "Y", "chunk", "cos", "curve", "cut", "disc", "ease", "fan", "flame", "flicker", "heap", "lay", "leaf", "leafy", "noise", "np", "pi", "ramp", "rgb", "rot", "ruffle", "shade", "sin", "skin", "spin", "tau", "tone", "unit", "wedge"]

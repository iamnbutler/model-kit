"""The guest mimic in backpack proportions, with the open mouth facing back."""

from handpaint import X, Y, ease, lay, np, rot, shade
from inn_mimic import (
    BAND, CRIMSON, DARK, DEEP, FRONT, GOLD, HINGE, LOAF, MID,
    MOUTH, OVER, SEAT, SQUARE, TOOTH, WIDE,
)
from inn_outfit_motion import chest_snap
from inn_paint import metal, timber
from inn_player import BUILD
from inn_shapes import closed, dome, limb, skin
from inn_wear import Wear, brushed


def tooth(m):
    """A big blunt cone."""
    part = m.part()
    h, r = 0.108, 0.050
    part.lathe([(r * 0.96, -0.010), (r, 0.010), (r * 0.84, h * 0.40), (r * 0.53, h * 0.74), (r * 0.25, h * 0.95), (0, h)], 13, brushed(TOOTH, 5, 0.03), shape=lambda a, q, y: (q * np.sin(a), y, 0.62 * q * np.cos(a)))
    return part


def band(m, y, out, w=WIDE, d=DEEP):
    a, b = out, out + 0.012
    rows = [(a - 0.006, y), (b - 0.005, y), (b, y + 0.005), (b, y + BAND - 0.005), (b - 0.005, y + BAND), (a - 0.006, y + BAND)]
    skin(m, [(w + o, d + o, h, SQUARE, MID) for o, h in rows], GOLD, crease=50)


def box(m):
    foot = 0.945
    skin(m, [(0, 0, SEAT + 0.001, SQUARE, MID), (WIDE * foot, DEEP * foot, SEAT + 0.001, SQUARE, MID)], CRIMSON, planar=True, density=0.3)
    skin(m, [(WIDE * foot, DEEP * foot, SEAT + 0.001, SQUARE, MID), (WIDE, DEEP, MOUTH - 0.004, SQUARE, MID)], CRIMSON)
    # The rim turns in and the walls run down into the dark.
    skin(m, [(WIDE - 0.034, DEEP - 0.034, MOUTH - 0.17, SQUARE, MID), (WIDE - 0.028, DEEP - 0.028, MOUTH - 0.010, SQUARE, MID)], DARK, inside=True, density=0.3)
    skin(m, [(0, 0, MOUTH - 0.165, SQUARE, MID), (WIDE - 0.03, DEEP - 0.03, MOUTH - 0.165, SQUARE, MID)], DARK, inside=True, planar=True, density=0.3)
    skin(m, [(WIDE + 0.004, DEEP + 0.004, MOUTH - 0.001, SQUARE, MID), (WIDE - 0.026, DEEP - 0.026, MOUTH - 0.001, SQUARE, MID), (WIDE - 0.030, DEEP - 0.030, MOUTH - 0.014, SQUARE, MID)], GOLD, crease=50, density=0.5)
    band(m, SEAT + 0.001, 0.0, WIDE * foot, DEEP * foot)
    band(m, MOUTH - BAND, 0.0)


def lid(m):
    w, d = WIDE + OVER, DEEP + OVER
    closed(m, dome(*(LOAF[k] for k in ("w", "d", "y", "high", "square", "z")), full=LOAF["full"], rows=12), CRIMSON, crease=80)
    band(m, MOUTH + 0.001, OVER - 0.012)
    skin(m, [(w - 0.010, d - 0.010, MOUTH + 0.002, SQUARE, MID), (w - 0.046, d - 0.046, MOUTH + 0.002, SQUARE, MID)], GOLD, inside=False, crease=50, density=0.5)
    skin(m, dome(w - 0.044, d - 0.044, MOUTH + 0.002, 0.20, SQUARE, MID, rows=4), DARK, inside=True, density=0.3)


# The backpack has a longer curl than the seated guest.
OUT = [(-0.150, 0.735, -0.13), (-0.150, 0.806, 0.00), (-0.152, 0.858, 0.12), (-0.168, 0.862, 0.215), (-0.212, 0.832, 0.290), (-0.272, 0.800, 0.360), (-0.318, 0.786, 0.430), (-0.336, 0.786, 0.495)]


def small(m, make, surfaces):
    """Keep the guest's profiles but use fewer samples across a backpack-sized panel."""
    part = m.part()
    make(part)
    for patch, spec in zip(part.patches, surfaces, strict=True):
        if spec is None:
            continue
        rows, columns, colour = spec
        p = patch.W.copy()
        if make is box and len(p) == 2 and np.ptp(p[:, :, 1]) > 0.3:
            p = np.stack((p[0], p.mean(0), p[1]))
            rows = [0, 1, 2]
        if make is box:
            # The inner wall extends to the waist, staying narrow by the neck.
            reach = np.clip((0.07 - p[..., 2]) / 0.27, 0, 1)
            low = np.clip((MOUTH - p[..., 1]) / 0.19, 0, 1)
            p[..., 2] -= reach * (0.034 + 0.018 * low)
        if make is lid:
            rise = np.maximum(p[..., 1] - MOUTH - BAND, 0)
            p[..., 1] += (0.315 - 1.12 * p[..., 0]**2) * rise
            p[..., 2] += 0.108 * ease(0, 0.24, rise)
        across = np.rint(np.linspace(0, p.shape[1] - 1, columns + 1)).astype(int)
        m.grid(p[rows][:, across], colour, flip=patch.flip, crease=patch.crease)


def chest(b=BUILD):
    """The bottom box sits against the back. The arched lid opens towards the sky."""
    m = Wear("back", dict(main="ffffff"), b)
    red = timber("a0584c", seed=21, bold=0.16)
    gold = metal("c59a5e", "ffe5a1", "7b4224", seed=9, turning=True)

    def bound(s):
        # Keep the two gold bands continuous over the fitted arch.
        d = np.abs(np.abs(s.p[:, 0]) - 0.300)
        strap = shade(gold(s), 0.14 * ease(0.042, 0.049, d))
        return lay(shade(red(s), -0.21 * ease(0.063, 0.05, d)), strap, ease(0.053, 0.047, d))

    with m.worn(), m.at((0, 0.502, -0.405), rot(180, Y), (0.712, 0.735, 0.88)), m.at(-Y * MOUTH):
        wall = [0, 1]
        rim = [0, 1, 4, 5]
        small(m, box, [
            (wall, 20, red), (wall, 20, red), (wall, 20, DARK), (wall, 20, DARK),
            ([0, 1, 2], 20, gold), (rim, 20, gold), (rim, 20, gold),
        ])
        with m.joint("Lid", HINGE), m.at(HINGE, rot(-25, X)), m.at(-HINGE):
            arch = [0, 1, 2, 3, 4, 5, 6]
            small(m, lid, [
                (arch, 36, bound), (arch, 36, bound), (rim, 36, gold),
                (wall, 20, gold), ([0, 2, 4], 20, DARK),
            ])
            fang = tooth(m)
            for x in (-0.329, -0.179, 0.179, 0.329):
                with m.at((x, MOUTH + 0.010, FRONT + OVER - 0.047), rot(180, X), (1.32, 1.09, 1)):
                    for patch in fang.patches:
                        m.grid(patch.W[:, [0, 2, 3, 5, 7, 8, 10, 11, 13]], brushed(TOOTH, 5, 0.03))
        # Curl the tongue down over the lip.
        tongue = []
        for x, y, z in OUT:
            t = max(0, (z - 0.215) / 0.28)
            tongue.append(((x + 0.15) * 0.18, y + 0.023 - 0.108 * t**2, z - 0.154 * t**2))
        limb(m, "Tongue", tongue, 2, lambda t: 0.112 + 0.037 * ease(0.60, 0.83, t), lambda t: 0.047,
             brushed("d27076", 7, 0.045), n=14, rows=4, square=0.91, tip=2.6)
    # Round off the inside of the lid to clear the tilted head even in a run.
    for patch in m.patches:
        if patch.joint == m.index("Lid"):
            x, y, z = (patch.W + b.nodes["back"]).transpose(2, 0, 1)
            # The hinge stays against the box. The dome wraps behind the head.
            inside = np.interp(y, [0.502, 0.585, 0.635, 0.70, 0.78, 0.85], [0.186, 0.215, 0.300, 0.370, 0.424, 0.44])
            limit = inside - x**2 * ease(0.56, 0.78, y) * 0.87
            patch.W[..., 2] -= 0.032 * np.logaddexp(0, (z + limit) / 0.032)
    chest_snap(m)
    return m

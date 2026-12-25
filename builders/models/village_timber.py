"""World Kit oak frames. The jetty projects 450 mm on all sides. Terrace
units meet at ±3.75 m and share one firewall and stack per joint. The
centre house keeps its own cross gable, even when used on its own.
"""

import thimblewick as t
from mesh import Mesh, V, X, Z, rot, tint
from streets import blind, brace, flashing, palette
from thimblewick import BOTH, CUT, DARK, GOLD, HONEY, IRON, OAK, STONE, TEAL, panel
from village import TILES, blocks, entry, stack, tiled

MODELS = {f"wk-{k}": ("near", "distant") for k in ("timber-house", "shop-front", "tavern")}
MODELS["wk-terrace-house"] = ("middle", "distant", "start", "start-distant", "end", "end-distant")


def storey(m, w, d, base, h, render, row=False):
    m.box((0, base + h / 2, 0), (w - 0.036 if row else w, h, d), render)
    for y, height, c in [(0.089, 0.178, OAK), (h - 0.097, 0.194, CUT)]:
        m.box((0, y + base, 0), (w if row else w + 0.163, height, d + 0.179), c)
    for s in BOTH:
        for j in BOTH:
            m.box(
                (s * (w / 2 - (0.134 if row else 0.041)), base + h / 2, j * (d / 2 - 0.041)),
                (0.258, h - 0.05, 0.258),
                OAK,
            )


def framed(wall, w, n, base, height, openings, paint, far):
    """Posts on the bay lines. Small raking struts land on the sill rail."""
    pitch = w / n
    for i in range(n + 1):
        x = -w / 2 + i * pitch
        if i and i < n:
            panel(wall, x, base + height / 2, 0.074, 0.163, height - 0.18, 0.094, OAK)
        if i == n:
            break
        x += pitch / 2
        kind = openings[i]
        y = base + height * 0.533
        if kind == "d":
            entry(wall, x, paint)
        elif kind == "b":
            continue
        elif kind == "a":
            t.door(wall, x, base + 0.014, 1.221, 2.046, paint, True)
        elif kind == "x":
            for s in BOTH:
                brace(
                    wall,
                    (x + s * (pitch / 2 - 0.067), base + 0.2),
                    (x - s * (pitch / 2 - 0.067), base + height - 0.18),
                    OAK,
                    0.014 + s * 0.011,
                    0.156,
                )
        else:
            t.window(wall, x, y, 1.34, 1.44, paint if kind in "sf" else None, far, rows=2)
            if kind == "f" and not far:
                t.flowerbox(wall, x, y - 0.925, 1.318, True)
            if (base or kind != "f") and not far:
                panel(wall, x, base + 0.624, 0.064, pitch, 0.124, 0.086, OAK)
                if not far:
                    for s in BOTH:
                        brace(
                            wall,
                            (x + s * (pitch / 2 - 0.112), base + 0.596),
                            (x + s * 0.396, base + 0.168),
                            CUT,
                            0.012,
                            0.128,
                        )


def sign(m, x, ale):
    panel(m, x, 2.782, 1.773, 0.107, 0.108, 1.804, IRON)
    m.beam((x, 2.353, 0.07), (x, 2.788, 0.793), 0.077, 0.09, IRON, X)
    for z in (0.931, 1.512):
        m.box((x, 2.558, z), (0.049, 0.41, 0.048), IRON)
    m.box((x, 2.169, 1.224), (0.14, 0.772, 1.056), OAK, b=0.046)
    for s in BOTH:
        art = Mesh()
        panel(art, 0, 0, 0.113, 0.916, 0.654, 0.072, TEAL)
        if ale:
            panel(art, -0.066, -0.04, 0.135, 0.372, 0.376, 0.031, GOLD)
            panel(art, -0.066, 0.164, 0.151, 0.423, 0.087, 0.051, "fff1ce")
            for a, b in [
                ((0.122, 0.078), (0.288, 0.078)),
                ((0.278, 0.078), (0.278, -0.146)),
                ((0.278, -0.146), (0.118, -0.146)),
            ]:
                brace(art, a, b, GOLD, 0.12, 0.053)
        else:
            for a in BOTH:
                t.disc(art, a * 0.091, -0.058, 0.154, 0.161, "e33734", 8)
            brace(art, (0, 0.057), (0.091, 0.236), GOLD, 0.125, 0.038)
            art.plane(V(-0.094, 0.163, 0.154), 0.202, 0.085, "86b43f")
        m.put(art, V(x, 2.169, 1.224), rot(s * 90))


def grocer(m, x):
    # A projecting apple stall under the striped roller.
    t.light(m, x, 1.657, 0.117, 2.776, 1.727, "ffd18c", 4, 2)
    m.box((x, 0.459, 0.346), (2.929, 0.918, 0.706), DARK)
    t.boards(m, x, 0.468, 0.738, 2.925, 0.886, TEAL, 7)
    for s in BOTH:
        panel(m, x + s * 1.432, 0.494, 0.753, 0.129, 0.906, 0.79, CUT)
        panel(m, x + s * 1.453, 1.71, 0.158, 0.143, 1.776, 0.177, OAK)
    panel(m, x, 0.956, 0.813, 3.08, 0.144, 0.86, HONEY)
    for i in range(3):
        u = x + (i - 1) * 0.928
        panel(m, u, 1.126, 0.767, 0.893, 0.218, 0.646, CUT)
        for j in range(3):
            m.lathe(
                V(u + 0.263 * (j - 1), 1.218, 0.462),
                [(0.104, 0), (0.139, 0.168), (0.073, 0.209)],
                5,
                ("bd3625", "91aa38", "ec9c2d")[i],
                caps=(False, True),
            )
    blind(m, x, 3.21, 2.805, 1.566, TEAL, 7, 0.438, True)
    sign(m, x + 1.759, False)


def gallery(m):
    panel(m, 0, 3.077, 1.486, 5.857, 0.242, 1.61, CUT)
    for i in (-1, 0, 1):
        x = i * 2.756
        m.box((x, 3.049, 1.297), (0.196, 6.098, 0.191), OAK)
        m.box((x, 0.186, 1.297), (0.329, 0.372, 0.336), STONE)
        m.box((x, 3.94, 1.297), (0.274, 0.16, 0.28), HONEY)
        m.beam((x, 2.307, 1.281), (x, 3.08, 0.39), 0.146, 0.141, CUT, X)
    for i in range(-11, 12):
        if i % 11:
            m.box((i * 0.25, 3.591, 1.297), (0.075, 0.811, 0.083), CUT)
    for s in BOTH:
        for i in range(1, 5):
            m.box((s * 2.756, 3.591, i * 0.257), (0.081, 0.813, 0.072), CUT)
        panel(m, s * 2.756, 4.028, 1.38, 0.179, 0.122, 1.46, HONEY)
    panel(m, 0, 4.023, 1.409, 5.873, 0.119, 0.206, HONEY)
    panel(m, 0, 5.844, 1.452, 5.933, 0.223, 0.226, CUT)
    for i in range(4):
        m.box(
            (0, 6.643 - i * 0.209, 0.101 + i * 0.491),
            (6.076, 0.174, 0.584),
            tint(TILES, 1.0 - 0.05 * (i % 2)),
            R=rot(21, X),
        )
    for s in BOTH:
        m.beam((s * 3.018, 6.596, -0.14), (s * 3.018, 5.742, 1.894), 0.141, 0.211, OAK, X)


def cross_gable(m, z, foot, rise, tiles, far, render):
    """Front-facing cross roof extending back into the main pitch."""
    face = Mesh()
    t.gable(face, 4.52, foot, foot + rise, 3.64, cream=render)
    m.put(face, (z - 1.82) * Z)
    front = Mesh()
    t.truss(front, 4.52, foot, foot + rise, False)
    t.porthole(front, 0, foot + 0.747, 0.117, 0.458, far)
    panel(front, 0, foot, 0.154, 4.624, 0.177, 0.197, OAK)
    t.elevation(m, front, 0, z)
    roof = Mesh()
    t.roof(
        roof,
        4.185,
        [(2.66 * (1 - i / 7), foot - 0.162 + (rise + 0.32) * i / 7) for i in range(8)],
        palette(tiles),
        far,
    )
    m.put(roof, (z - 1.623) * Z)


def build(key, state):
    far = state.endswith("distant")
    row = key == "wk-terrace-house"
    tavern = key == "wk-tavern"
    shop = key == "wk-shop-front"
    unit = state.split("-")[0] if state.startswith(("start", "end")) else "middle"
    render, paint = (
        {"start": ("e5ae65", TEAL), "end": ("de8663", "374e60"), "middle": ("ffe4b8", "9e3331")}[unit]
        if row
        else (("dba759", "993637") if tavern else ("ddaa83", TEAL) if shop else ("f9deae", "20605a"))
    )
    w, d = (7.5, 7.5) if row else (7.5, 5) if tavern else (10, 7.5)
    a, b = (w, d) if row else (w + 0.9, d + 0.9)
    jet = 3.3
    peak = 6.19
    rise = b * 0.422
    m = Mesh(ao=0.68)
    storey(m, w, d, 0, jet - 0.144, "bc7352" if shop else render, row)
    storey(m, a, b, jet, peak - jet, render, row)
    m.box((0, jet - 0.093, 0), (a - 0.013 if row else a + 0.098, 0.235, b + 0.127), DARK)
    m.box((0, 0.24, 0), (w - 0.014 if row else w + 0.058, 0.48, d + 0.066), "806a5c")
    for angle in (0, 180, -90, 90):
        side = abs(angle) == 90
        outer = not row or not side or (angle == -90 and unit == "start") or (angle == 90 and unit == "end")
        if not outer:
            continue
        low, high = (d, b) if side else (w, a)
        n = round(low / 2.5)
        wall = Mesh()
        if not far:
            blocks(wall, low, 0.482, 0, 0.048)
        panel(wall, 0, 0.484, 0.085, low, 0.121, 0.116, CUT)
        lower, upper = {2: ("wx", "sw"), 3: ("wxw", "wsw"), 4: ("wxsw", "wsxw")}[n]
        if angle == 0:
            lower = "fds"
            upper = "sws" if n == 3 else "swws"
            if n == 4:
                lower = "fbbf" if not shop else "bbbs"
                entry(wall, 0, paint)
                t.lantern(wall, 1.16, 2.102, far)
                if shop:
                    grocer(wall, -3.14)

            else:
                t.lantern(wall, 1.068, 2.139, far)
                if tavern:
                    sign(wall, -1.226, True)
        if n == 4 and not angle:
            for s, k in enumerate((lower[0], lower[-1])):
                bay = Mesh()
                framed(bay, 2.5, 1, 0, jet - 0.18, k, paint, far)
                wall.put(bay, X * (s * 2 - 1) * 3.75)
                if not shop or s:
                    panel(wall, (s * 2 - 1) * 2.179, 1.683, 0.098, 0.182, 2.89, 0.134, OAK)
                if not shop:
                    brace(wall, ((s * 2 - 1) * 2.17, 1.754), ((s * 2 - 1) * 0.812, 3.01), CUT, 0.023, 0.176)
        else:
            framed(
                wall,
                low,
                n,
                0,
                jet - 0.18,
                lower,
                paint,
                far or (angle != 0 and (shop or tavern)) or (angle == 180 and not row),
            )
        if shop and not far:
            for i in range(4):
                u = low * 0.5 - 0.376
                wall.plane(
                    V(u, 0.698 + 0.16 * i, 0.016),
                    0.343 if i % 2 else 0.47,
                    0.129,
                    ("a25139", "984d38")[i % 2],
                )
        if not row:
            for i in range(n * 2 + 1):
                x = (i / n / 2 - 0.5) * (low - 0.28)
                panel(wall, x, 3.036, 0.522, 0.171, 0.201, 0.574, CUT)
                if not far and i % 2 == 0 and angle != 180 and (not shop or not angle):
                    wall.beam((x, 2.621, 0.015), (x, 3.026, 0.405), 0.137, 0.137, OAK, X)
        t.elevation(m, wall, angle, (w if side else d) / 2)
        wall = Mesh()
        framed(
            wall,
            high,
            n,
            jet,
            peak - jet,
            "aw" if tavern and angle == 90 else upper,
            paint,
            far or (angle != 0 and shop),
        )
        if side:
            t.truss(wall, b, peak, peak + rise, False)
            t.porthole(wall, 0, peak + rise * 0.386, 0.124, 0.557, far)
        if angle == 90 and tavern:
            gallery(wall)
        t.elevation(m, wall, angle, (a if side else b) / 2)
    t.gable(m, b, peak, peak + rise - 0.056, a - 0.036 if row else a, True, render)
    tiles = "99422c" if shop else TILES
    verge = {"start": -0.452, "end": 0.452, "middle": 0}[unit] if row else 0
    profile = tiled(
        m,
        a + (abs(verge) if row else 0.93),
        b / 2,
        peak,
        tiles,
        8 if shop else 10,
        rise,
        far=far,
        offset=verge / 2,
    )
    if row:
        if unit == "middle":
            cross_gable(m, b / 2 + 0.558, peak, 2.119, tiles, far, render)
        if unit != "end":
            for s in BOTH:
                m.beam(
                    (3.75, peak - 0.191, s * (b / 2 + 0.41)),
                    (3.75, peak + rise + 0.121, 0),
                    0.198,
                    0.296,
                    "aa8b7d",
                    X,
                )
            stack(m, 3.75, peak + rise - 0.42, peak + rise + 1.073, far=far)
    else:
        x = a * 0.253
        stack(m, x, flashing(m, profile, x, -0.94, 0.73, True), peak + rise + 0.89, -0.94, not shop, far)
    return m

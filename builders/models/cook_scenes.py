"""Recipes for the cooking game set: finished dishes, step-by-step cooking and whole restaurants.

Placements are in metres on the 1 m grid. A station's worktop is 0.9 m up, and
each thing sits at the `top` socket of whatever is under it.
"""

import json
from math import cos, radians, sin

from catalog_fields import classification

TOP, HOB, BOARD, PAN, PLATE, TOAST = 0.9, 0.925, 0.035, 0.018, 0.022, 0.03


def put(key, x, y, z, turn=0, state=None, scale=1, tilt=(0, 0)):
    """A placement. tilt is pitch and roll in degrees, applied before the turn."""
    a, b, c = radians(turn) / 2, radians(tilt[0]) / 2, radians(tilt[1]) / 2
    q = [
        cos(a) * sin(b) * cos(c) + sin(a) * cos(b) * sin(c),
        sin(a) * cos(b) * cos(c) - cos(a) * sin(b) * sin(c),
        cos(a) * cos(b) * sin(c) - sin(a) * sin(b) * cos(c),
        cos(a) * cos(b) * cos(c) + sin(a) * sin(b) * sin(c),
    ]
    part = {"id": "cook-" + key}
    if state:
        part["state"] = state
    part["translation"] = [round(float(v), 4) for v in (x, y, z)]
    if turn or any(tilt):
        n = sum(v * v for v in q) ** 0.5
        part["rotation"] = [round(v / n, 8) for v in q]
    if scale != 1:
        part["scale"] = list(scale) if isinstance(scale, tuple) else [scale] * 3
    return part


def moved(parts, x=0.0, y=0.0, z=0.0, turn=0):
    """The same parts carried somewhere else as one group."""
    a = radians(turn)
    out = []
    for p in parts:
        u, v, w = p["translation"]
        q = dict(p, translation=[round(x + u * cos(a) + w * sin(a), 4), round(y + v, 4), round(z - u * sin(a) + w * cos(a), 4)])
        if turn:
            i, j, k, r = p.get("rotation", [0, 0, 0, 1])
            s, c = sin(a / 2), cos(a / 2)
            q["rotation"] = [round(n, 8) for n in (c * i + s * k, c * j + s * r, c * k - s * i, c * r - s * j)]
        out.append(q)
    return out


def stack(keys, y=0.0, x=0.0, z=0.0):
    """Layers resting on one another. Each entry is (key, state, height, turn)."""
    out = []
    for key, state, high, turn in keys:
        out.append(put(key, x, y, z, turn, state))
        y += high
    return out


# Burgers

LAYERS = {
    "base": ("burger-bun", "base", 0.046),
    "crown": ("burger-bun", "crown", 0.1),
    "patty": ("patty", "cooked", 0.046),
    "cheese": ("cheese", "melted", 0.008),
    "slice": ("cheese", "sliced", 0.008),
    "lettuce": ("lettuce", "leaf", 0.012),
    "tomato": ("tomato", "sliced", 0.023),
    "onion": ("onion", "sliced", 0.022),
    "bacon": ("bacon", "cooked", 0.02),
    "egg": ("egg", "fried", 0.016),
    "gherkin": ("cucumber", "sliced", 0.019),
}


def burger(*names, gap=0.0):
    rows = [(LAYERS[n][0], LAYERS[n][1], LAYERS[n][2] + gap, 17 * i if n not in ("base", "crown") else 0) for i, n in enumerate(names)]
    return stack(rows)


CLASSIC = ("base", "lettuce", "patty", "cheese", "tomato", "onion", "crown")


# Breakfast


def avocado_toast(x=0.0, y=0.0, z=0.0, turn=0, done=True):
    parts = [put("bread", 0, 0, 0, 0, "toast"), put("avocado", 0, TOAST, 0, 0, "spread")]
    if done:
        parts += [put("avocado", 0.0, TOAST + 0.02, 0.01, 8, "sliced", 0.78), put("garnish", 0, TOAST + 0.034, 0, 40, "chilli-flakes")]
    return moved(parts, x, y, z, turn)


# Offsets from the plate's `top` socket: x, z, turn, scale.
ON_PLATE = {
    "toast": (-0.112, 0.0, 16, 1),
    "eggs": (0.135, 0.092, 20, 0.92),
    "mushrooms": (0.13, -0.115, 70, 0.85),
}


def breakfast(x=0.0, y=0.0, z=0.0, turn=0):
    """The finished plate, centred on the plate's pivot."""
    a, b, c = ON_PLATE.values()
    return moved(
        [
            put("plate", 0, 0, 0),
            *avocado_toast(a[0], PLATE, a[1], a[2]),
            put("scrambled-eggs", b[0], PLATE, b[1], b[2], "cooked", b[3]),
            put("pan-mushrooms", c[0], PLATE, c[1], c[2], "cooked", c[3]),
        ],
        x,
        y,
        z,
        turn,
    )


# Other finished dishes. y is the level of the plate, bowl or board under them.


def on_plate(*parts):
    return [put("plate", 0, 0, 0), *parts]


def pizza(*tops, box=False):
    y = 0.012 if box else 0.0
    out = [put("pizza-box", 0, 0, 0, 0, "open")] if box else []
    out.append(put("pizza", 0, y, 0, 0, "baked"))
    return out + [put(k, 0, y + 0.024 + 0.004 * i, 0, 30 * i, st) for i, (k, st) in enumerate(tops)]


def hot_dog(*sauces):
    return [put("hot-dog-bun", 0, 0, 0), put("sausage", 0, 0.05, 0.006, 0, "cooked"), *[put("sauce", 0.012 * (2 * i - 1), 0.117 + 0.003 * i, -0.002 + 0.004 * i, 0, k, (1.0, 0.7, 0.3)) for i, k in enumerate(sauces)]]


def fish_and_chips():
    return on_plate(put("chips", -0.08, PLATE, 0.045, 20, "cooked"), put("fish", 0.02, PLATE + 0.055, -0.035, 24, "fried"), put("lemon", 0.15, PLATE, 0.12, 60, "wedges", 0.62), put("sauce", 0.16, PLATE, -0.13, 0, "dollop"))


def steak_dinner():
    return on_plate(put("steak", -0.05, PLATE, 0.06, 14, "medium"), put("butter", -0.06, PLATE + 0.053, 0.06, 30, "pat", 0.8), put("chips", 0.03, PLATE, -0.11, 60, "cooked", 0.85), put("broccoli", 0.17, PLATE, 0.05, 40, "chopped", 0.42))


def roast():
    return [
        put("serving-tray", 0, 0, 0),
        put("chicken", 0, 0.02, -0.02, 28, "roast"),
        *[put("potato", x, 0.012, z, t, "whole", 0.62) for x, z, t in ((-0.22, 0.05, 20), (-0.2, 0.17, 80), (0.21, 0.13, 40), (0.24, 0.0, 110))],
        *[put("carrot", x, 0.012, z, t, "whole", 0.5) for x, z, t in ((-0.05, 0.25, 8), (0.09, 0.26, -14))],
        put("basil", 0.0, 0.012, -0.25, 20, "sprig", 0.8),
    ]


def pasta(sauce):
    return [put("bowl", 0, 0, 0), put("spaghetti", 0, 0.058, 0, 0, "cooked"), put("pasta-sauce", 0, 0.118, 0, 0, sauce)]


def ramen():
    y = 0.12
    return [
        put("noodle-bowl", 0, 0, 0),
        put("soup", 0, y - 0.006, 0, 0, "broth", 1.2),
        put("noodles", -0.02, y - 0.022, 0.02, 0, "cooked", 0.95),
        put("pork-slices", 0.075, y + 0.004, -0.06, -30, None, 0.85),
        put("egg", -0.085, y + 0.002, -0.05, 20, "boiled", 0.7),
        put("fish-cake", 0.09, y + 0.006, 0.07, 10, None, 0.85),
        put("nori", -0.05, y - 0.02, -0.125, 0, "strips", 0.95),
        put("spring-onion", -0.03, y + 0.018, 0.075, 0, "chopped", 0.5),
    ]


def sushi():
    y = 0.052
    return [
        put("sushi-board", 0, 0, 0),
        put("nigiri", -0.17, y, 0.0, 90, "salmon", 0.8),
        put("sushi-roll", 0.03, y, 0.0, 0, "avocado", 0.62),
        put("wasabi-ginger", 0.21, y, 0.05, 0, None, 0.7),
    ]


def salad():
    return [put("bowl", 0, 0, 0), put("lettuce", 0, 0.075, 0, 0, "shredded", 0.96), put("tomato", 0.05, 0.12, 0.04, 0, "chopped", 0.5), put("cucumber", -0.055, 0.128, 0.03, 20, "sliced", 0.5), put("onion", 0.0, 0.128, -0.055, 0, "sliced", 0.45), put("olives", 0.01, 0.142, 0.02, 0, "sliced", 0.5)]


def tacos():
    out = on_plate()
    for i in range(3):
        x = (i - 1) * 0.105
        out += [put("tortilla", x, PLATE, 0, 84 + 6 * i, "crisp", 0.72), put("mince", x, PLATE + 0.05, 0, 40 * i, "cooked", 0.36), put("lettuce", x, PLATE + 0.075, 0.0, 70 * i, "shredded", 0.3), put("tomato", x, PLATE + 0.095, 0.0, 50 * i, "chopped", 0.26)]
    return out


def pancakes(top, n=4):
    rows = [put("pancake", 0.006 * ((i * 2) % 3 - 1), PLATE + 0.0262 * i, 0.005 * ((i * 5) % 3 - 1), 40 * i, "cooked") for i in range(n)]
    return on_plate(*rows, put("pancake-topping", 0, PLATE + 0.0262 * n, 0, 0, top))


def cake(flavour, top, layers=2):
    out, y = [], 0.0
    for i in range(layers):
        out.append(put("sponge", 0, y, 0, 50 * i, "baked"))
        y += 0.07
        out.append(put("frosting", 0, y, 0, 40 * i, flavour))
        y += 0.02
    return [*out, put("cake-topper", 0, y + (0.0 if top == "candles" else 0.012), 0, 0, top)]


def pie(filling, lid="baked"):
    return [put("pie-dish", 0, 0, 0), put("pie-crust", 0, 0.01, 0, 0, "baked"), put("pie-filling", 0, 0.02, 0, 0, filling), *([put("pie-lid", 0, 0.066, 0, 0, lid)] if lid else [])]


def cone(*scoops):
    return [put("ice-cream-cone", 0, 0, 0), *[put("ice-cream", 0, 0.205 + 0.088 * i, 0, 50 * i, k) for i, k in enumerate(scoops)]]


def fry_up():
    return on_plate(put("egg", -0.09, PLATE, 0.06, 0, "fried", 0.78), put("bacon", 0.06, PLATE, -0.125, 8, "cooked", 0.72), put("sausage", 0.12, PLATE, 0.0, 70, "cooked", 0.62), put("tomato", 0.05, PLATE, 0.14, 0, "sliced", 0.45), put("pan-mushrooms", -0.12, PLATE, -0.1, 0, "cooked", 0.62))


def counters(n, finish="teal", x0=None, kinds=("counter",)):
    x0 = -(n - 1) / 2 if x0 is None else x0
    return [put(kinds[i % len(kinds)], x0 + i, 0, 0, 0, finish) for i in range(n)]


def gather():
    return [put("crate", i - 2, 0, 0, 0, s) for i, s in enumerate(("bread", "avocado", "mushroom", "egg", "orange"))]


def chop():
    b = TOP + BOARD
    return [
        *counters(4),
        *[put("chopping-board", x, TOP, 0.04) for x in (-1.5, -0.5, 0.5, 1.5)],
        put("avocado", -1.56, b, 0.0, 20, "whole"),
        put("chefs-knife", -1.44, b, 0.2, 12),
        put("avocado", -0.5, b, 0.04, 12, "halved"),
        put("avocado", 0.36, b, 0.08, 0, "mashed"),
        put("avocado", 0.64, b, 0.06, -70, "sliced", 0.85),
        put("avocado", 0.36, TOP, -0.33, 60, "skins", 0.9),
        put("mushroom", 1.28, b, -0.06, 20, "whole", 0.9),
        put("mushroom", 1.58, b, 0.04, 0, "sliced"),
        put("chefs-knife", 1.52, b, 0.24, 6),
    ]


def toast_steps():
    b = TOP + BOARD
    return [
        *counters(4),
        put("chopping-board", -1.5, TOP, 0.04),
        put("bread", -1.62, b, -0.02, 84, "loaf", 0.92),
        put("bread", -1.3, b, 0.08, 20, "sliced"),
        put("toaster", -0.5, TOP, -0.05, 0, "toasting"),
        put("toaster", 0.5, TOP, -0.05, 0, "popped"),
        put("chopping-board", 1.5, TOP, 0.04),
        *avocado_toast(1.48, b, 0.04, 14),
        put("oil-bottle", 1.2, TOP, -0.34, 20),
        put("pepper-mill", 1.82, TOP, -0.34),
    ]


def egg_steps():
    return [
        *counters(3),
        put("egg", -1.24, TOP, 0.2, 30, "whole"),
        put("egg", -1.12, TOP, 0.31, 100, "whole"),
        put("mixing-bowl", -0.86, TOP, -0.02, 0, "empty"),
        put("egg", -0.86, TOP + 0.017, -0.02, 0, "cracked", 0.72),
        put("egg", -1.24, TOP, -0.2, 20, "shells"),
        put("mixing-bowl", 0, TOP, 0.02, 0, "empty"),
        put("egg", 0, TOP + 0.105, 0.02, 0, "beaten"),
        put("whisk", 0.12, TOP + 0.13, 0.0, 28, None, 1, (0, -30)),
        put("milk", -0.33, TOP, -0.3, 0, "bottle"),
        put("butter", 0.86, TOP, 0.12, 12, "block"),
        put("butter", 1.18, TOP, 0.2, -20, "pat"),
        put("salt-cellar", 1.2, TOP, -0.2),
        put("pepper-mill", 0.84, TOP, -0.26),
    ]


def fry():
    f = HOB + PAN
    row = [("scrambled-eggs", "raw"), ("scrambled-eggs", "setting"), ("scrambled-eggs", "cooked"), ("pan-mushrooms", "raw"), ("pan-mushrooms", "cooked")]
    parts = [put("hob", i - 2, 0, 0, 0, "lit") for i in range(5)]
    for i, (key, state) in enumerate(row):
        parts += [put("frying-pan", i - 2, HOB, 0, 14 if i % 2 else -10), put(key, i - 2, f, 0, 30 * i, state)]
    parts += [put("turner", -1.0, f + 0.03, 0.1, 118, None, 1, (0, -14)), put("wooden-spoon", 1.98, f + 0.04, 0.05, 70, None, 1, (0, -16))]
    return parts


def juice():
    b = TOP + BOARD
    return [
        *counters(3),
        put("chopping-board", -1, TOP, 0.04),
        put("orange", -1.02, b, 0.02, 0, "halved"),
        put("chefs-knife", -0.94, b, 0.2, 8),
        put("orange", -1.28, TOP, -0.33, 0, "whole"),
        put("orange", -1.06, TOP, -0.36, 80, "whole"),
        put("juicer", -0.02, TOP, -0.06),
        put("tumbler", -0.02, TOP + 0.05, -0.01, 0, "orange"),
        put("orange", 0.78, TOP, 0.2, 14, "squeezed"),
        put("tumbler", 1.14, TOP, 0.0, 0, "orange"),
        put("tumbler", 1.3, TOP, -0.2, 0, "orange"),
    ]


def plating():
    p = TOP + 0.004
    w = p + PLATE
    return [
        put("pass", -1, 0, 0, 0, "lit"),
        put("pass", 0, 0, 0, 0, "lit"),
        put("pass", 1, 0, 0, 0, "lit"),
        put("plate", -1, p, 0.06),
        *avocado_toast(-1.112, w, 0.06, 16),
        put("plate", 0, p, 0.06),
        *avocado_toast(-0.112, w, 0.06, 16),
        put("scrambled-eggs", 0.135, w, 0.152, 20, "cooked", 0.92),
        *breakfast(0.95, p, 0.06),
        put("tumbler", 1.38, p, 0.26, 0, "orange"),
    ]


def washing():
    return [
        put("bin", -1.35, 0, 0.0, 0, "full"),
        put("sink", -0.5, 0, 0, 0, "suds"),
        put("dish-rack", 0.5, 0, 0, 0, "full"),
        put("counter", 1.5, 0, 0, 0, "teal"),
        put("plate-stack", 1.32, TOP, 0.0, 0, "clean"),
        put("plate", 1.68, TOP, 0.12, 0, "dirty", 1),
    ]


# Whole restaurants. Tile centres run from (0, 0) at the back left to (7, 5).

WIDE, DEEP = 8, 6
THEMES = {
    "breakfast": dict(wall="harbour", floor="planks", look="teal", table="trattoria-table", chair="harbour-chair"),
    "trattoria": dict(wall="trattoria", floor="terracotta", look="olive", table="trattoria-table", chair="trattoria-chair"),
    "diner": dict(wall="diner", floor="chequer", look="cherry", table="diner-table", chair="diner-chair"),
    "noodle": dict(wall="noodle", floor="dark-planks", look="walnut", table="noodle-table", chair="noodle-stool"),
    "harbour": dict(wall="harbour", floor="bleached-boards", look="navy", table="harbour-table", chair="harbour-chair"),
}
TABLES = ((1.2, 4.55), (3.95, 4.7), (6.5, 4.5))


def shell(theme):
    """Floor, a tiled kitchen at the back, two finished walls and an open front and side."""
    t = THEMES[theme]
    out = [put("floor-tile", x, 0, z, 0, "quarry" if z < 3 else t["floor"]) for x in range(WIDE) for z in range(DEEP)]
    out += [put("wall-window" if x in (2, 6) else "wall", x, 0, -0.5, 0, "tiled-kitchen") for x in range(WIDE)]
    out += [put("wall", -0.5, 0, z, 90, "tiled-kitchen") for z in range(3)]
    out += [put("wall-window" if z == 4 else "wall", -0.5, 0, z, 90, t["wall"]) for z in range(3, DEEP)]
    out += [put("wall-post", -0.5, 0, -0.5, 0, "tiled-kitchen"), put("wall-post", WIDE - 0.5, 0, -0.5, 0, "tiled-kitchen"), put("wall-post", -0.5, 0, 2.5, 0, t["wall"]), put("wall-post", -0.5, 0, DEEP - 0.5, 0, t["wall"])]
    return out


def diners(theme, seats, meal, drink):
    """Three tables. The first guest faces the open front and the second sits side on."""
    t = THEMES[theme]
    out = []
    for i, (x, z) in enumerate(TABLES):
        out.append(put(t["table"], x, 0, z))
        for j, who in enumerate(seats[i]):
            cx, cz, turn = (x, z - 0.8, 0) if j == 0 else (x + 0.8, z, -90)
            out.append(put(t["chair"], cx, 0, cz, turn))
            if not who:
                continue
            out.append(put("seated-guest", cx, 0, cz, turn, who))
            px, pz = (x - 0.1, z - 0.25) if j == 0 else (x + 0.23, z + 0.21)
            dish = meal(2 * i + j)
            if dish:
                out += moved(dish, px, 0.752, pz, turn)
                gx, gz = (x - 0.39, z + 0.03) if j == 0 else (x - 0.1, z + 0.38)
                out.append(put(drink[0], gx, 0.752, gz, 0, drink[1]))
    return out


def carried(parts, who, x, z, turn):
    """A member of staff holding something at their `hands` socket."""
    a = radians(turn)
    return [put("staff-at-work", x, 0, z, turn, who), *moved(parts, x + 0.559 * sin(a), 0.774, z + 0.559 * cos(a), turn)]


def on_board(x, z, turn, *parts):
    return moved([put("chopping-board", 0, TOP, 0.06), *parts], x, 0, z, turn)


def breakfast_room():
    b = TOP + BOARD
    w = "teal"
    parts = [
        *shell("breakfast"),
        # Along the back wall.
        put("fridge", 0, 0, 0.02, 0, "closed"),
        put("sink", 1, 0, 0, 0, "suds"),
        put("dish-rack", 2, 0, 0, 0, "full"),
        put("hob", 3, 0, 0, 0, "lit"),
        put("frying-pan", 3, HOB, 0, -10),
        put("scrambled-eggs", 3, HOB + PAN, 0, 0, "setting"),
        put("hob", 4, 0, 0, 0, "lit"),
        put("frying-pan", 4, HOB, 0, 12),
        put("pan-mushrooms", 4, HOB + PAN, 0, 40, "cooked"),
        put("extractor", 3.5, 1.42, 0),
        put("counter", 5, 0, 0, 0, w),
        put("toaster", 5, TOP, -0.06, 0, "popped"),
        put("drawer-counter", 6, 0, 0, 0, w),
        put("juicer", 5.86, TOP, -0.08),
        put("tumbler", 5.86, TOP + 0.05, -0.03, 0, "orange"),
        put("orange", 6.2, TOP, 0.14, 20, "squeezed", 0.9),
        put("crate", 7, 0, 0, 0, "orange"),
        # Stores down both sides.
        put("crate", 0, 0, 1.02, 90, "bread"),
        put("crate", 0, 0, 2.02, 90, "avocado"),
        put("crate", 7, 0, 1.02, -90, "egg"),
        put("crate", 7, 0, 2.02, -90, "mushroom"),
        # The island, with the doors facing the cooks.
        put("counter", 2, 0, 2, 180, w),
        *on_board(2, 2, 180, put("avocado", 0.1, b, 0.1, 10, "sliced", 0.9), put("avocado", -0.18, b, 0.02, 40, "halved", 0.8)),
        put("counter", 3, 0, 2, 180, w),
        *on_board(3, 2, 180),
        *avocado_toast(2.9, b, 1.94, 190),
        put("oil-bottle", 3.34, TOP, 2.2),
        put("pass", 4, 0, 2, 0, "lit"),
        *breakfast(4, TOP + 0.004, 2.06),
        put("pass", 5, 0, 2, 0, "lit"),
        *breakfast(4.92, TOP + 0.004, 2.06),
        put("tumbler", 5.34, TOP + 0.004, 2.2, 0, "orange"),
        put("service-bell", 5.38, TOP + 0.004, 1.86, 0, None, 0.7),
        # Staff.
        put("staff-at-work", 1, 0, 0.92, 180, "washing"),
        put("staff-at-work", 2.0, 0, 1.18, 0, "chopping"),
        put("staff-at-work", 3.0, 0, 0.9, 180, "stirring"),
        put("chef", 5.75, 0, 0.95, 205, "frog"),
        *carried(breakfast(), "serving", 2.55, 3.35, 32),
        # On the walls.
        put("wall-shelf", 1.5, 1.34, -0.44, 0, "stocked"),
        put("wall-clock", 5.0, 1.75, -0.43),
        put("tool-rail", 6.9, 1.62, -0.43),
        put("wall-picture", -0.43, 1.55, 4.95, 90, "boat"),
        put("flower-jug", TABLES[1][0] + 0.36, 0.75, TABLES[1][1] - 0.38, 0, None, 0.8),
        put("doormat", 5.25, 0.001, 5.2, 0),
        put("menu-board", 7.3, 0, 3.0, -24, "burger"),
        put("olive-tree", 0.02, 0, 2.95),
        put("bin", 0.95, 0, 2.3, 0, "empty", 0.85),
    ]
    parts += diners("breakfast", (("cat", "rabbit"), ("bear", None), ("pig", "fox")), lambda i: breakfast() if i in (0, 1, 2, 4) else None, ("tumbler", "orange"))
    x, z = TABLES[2]
    parts += [put("order-bubble", x + 0.8, 1.66, z, 20, "waiting", 0.95), put("tumbler", x + 0.82, 1.98, z + 0.07, 20, "orange", 0.95)]
    return parts


def trattoria_room():
    b, w = TOP + BOARD, "olive"
    pie = lambda *tops: [put("plate", 0, 0, 0), *moved(pizza(*tops), 0, 0.03, 0)]  # noqa: E731
    dishes = [pie(("pepperoni", "baked")), pasta("tomato"), pasta("bolognese"), None, pie(("pizza-topping", "margherita")), pie(("pizza-topping", "veg"))]
    parts = [
        *shell("trattoria"),
        put("pizza-oven", 0.52, 0, 0.52, 0, "lit"),
        put("prep-counter", 2, 0, 0),
        put("counter", 3, 0, 0, 0, w),
        put("dough", 2.96, TOP, 0.04, 0, "rolled"),
        put("rolling-pin", 3.0, TOP + 0.02, 0.3, 8),
        put("flour", 3.36, TOP, -0.26, -12, "sack", 0.9),
        put("hob", 4, 0, 0, 0, "lit"),
        put("stockpot", 4, HOB, 0),
        put("soup", 4, HOB + 0.21, 0, 0, "tomato", 1.36),
        put("hob", 5, 0, 0, 0, "lit"),
        put("saucepan", 5, HOB, 0, 20),
        put("sink", 6, 0, 0, 0, "suds"),
        put("fridge", 7, 0, 0.02, 0, "closed"),
        put("crate", 7, 0, 1.02, -90, "tomato"),
        put("crate", 7, 0, 2.02, -90, "cheese"),
        put("counter", 2, 0, 2, 180, w),
        *on_board(2, 2, 180, put("tomato", 0.12, b, 0.08, 0, "sliced", 0.8), put("basil", -0.2, b, 0.0, 30, "sprig", 0.8)),
        put("counter", 3, 0, 2, 180, w),
        *moved(pizza(("pepperoni", "sliced")), 3, TOP, 2.0),
        put("pass", 4, 0, 2, 0, "olive"),
        *moved(pie(("pizza-topping", "margherita")), 4, TOP + 0.004, 2.06),
        put("pass", 5, 0, 2, 0, "olive"),
        *moved(pasta("tomato"), 4.9, TOP + 0.004, 2.04),
        put("wine-glass", 5.32, TOP + 0.004, 2.18, 0, "red"),
        *carried(moved(pizza(("pepperoni", "sliced")), 0, 0, 0.0), "carrying", 0.5, 2.5, 180),
        put("staff-at-work", 2.0, 0, 1.18, 0, "chopping"),
        put("staff-at-work", 4.0, 0, 0.9, 180, "stirring"),
        put("staff-at-work", 6, 0, 0.92, 180, "washing"),
        *carried(pie(("pizza-topping", "veg")), "serving", 2.55, 3.35, 32),
        put("hanging-string", 3.1, 1.95, -0.42, 0, "garlic"),
        put("hanging-string", 3.4, 1.95, -0.42, 0, "chilli"),
        put("hanging-string", 5.6, 1.95, -0.42, 0, "onion"),
        put("wall-picture", -0.43, 1.5, 4.95, 90, "hills"),
        *[put("vine-garland", -0.42, 2.06, z, 90) for z in (3, 5)],
        put("olive-tree", 0.02, 0, 3.0),
        put("menu-board", 7.3, 0, 3.0, -24, "pizza"),
        put("doormat", 5.25, 0.001, 5.2, 0),
        *[put("bottle-candle", x + 0.38, 0.75, z - 0.36) for x, z in TABLES],
    ]
    return parts + diners("trattoria", (("bear", "cat"), ("fox", None), ("rabbit", "frog")), lambda i: dishes[i], ("wine-glass", "red"))


def diner_room():
    b, w = TOP + BOARD, "cherry"
    basket = lambda n: [put("burger-basket", 0, 0, 0), *moved(burger(*n), -0.07, 0.022, 0), put("chips", 0.11, 0.022, 0.0, 30, "cooked", 0.62)]  # noqa: E731
    big, small = ("base", "lettuce", "patty", "cheese", "tomato", "crown"), ("base", "patty", "cheese", "crown")
    parts = [
        *shell("diner"),
        put("fridge", 0, 0, 0.02, 0, "closed"),
        put("fryer", 1, 0, 0, 0, "frying"),
        put("grill", 2, 0, 0, 0, "hot"),
        *[put("patty", 2 + x, 0.905, z, 0, st, 0.9) for x, z, st in ((-0.23, -0.17, "cooked"), (0.2, -0.17, "raw"), (-0.23, 0.18, "cooked"))],
        put("egg", 2.2, 0.905, 0.17, 0, "fried", 0.8),
        put("extractor", 1.5, 1.42, 0),
        put("prep-counter", 3, 0, 0),
        put("counter", 4, 0, 0, 0, w),
        put("shake-mixer", 3.8, TOP, -0.12, 0, "mixing"),
        put("milkshake", 4.2, TOP, 0.05, 0, "strawberry"),
        put("counter", 5, 0, 0, 0, w),
        put("drinks-fountain", 5, TOP, -0.16),
        put("counter", 6, 0, 0, 0, w),
        put("soft-serve", 6, TOP, -0.14),
        put("sink", 7, 0, 0, 0, "dirty"),
        put("crate", 0, 0, 1.02, 90, "bun"),
        put("crate", 0, 0, 2.02, 90, "potato"),
        put("counter", 1.95, 0, 2, 180, w),
        *on_board(1.95, 2, 180, put("onion", 0.14, b, 0.08, 0, "sliced", 0.75), put("tomato", -0.16, b, 0.04, 0, "sliced", 0.75)),
        *[put("bar-counter", x, 0, 2, 0, w) for x in (3, 4, 5, 6)],
        *[put("bar-stool", x, 0, 2.95, 180, "diner") for x in (3.1, 4.2, 5.3)],
        *[put("seated-guest", x, 0.326, 2.95, 180, who) for x, who in ((3.1, "bear"), (5.3, "rabbit"))],
        *moved(basket(big), 3.0, 1.05, 2.12, 180),
        put("milkshake", 3.42, 1.05, 2.12, 0, "chocolate"),
        *moved(basket(small), 5.2, 1.05, 2.12, 180),
        put("tumbler", 5.62, 1.05, 2.1, 0, "cola"),
        put("napkin-holder", 4.25, 1.05, 1.95, 0),
        put("staff-at-work", 1.95, 0, 1.18, 0, "chopping"),
        put("staff-at-work", 1.15, 0, 0.95, 180, "stirring"),
        put("chef", 5.0, 0, 1.05, 20, "rabbit"),
        put("jukebox", 0.0, 0, 3.05, 90),
        put("wall-picture", -0.43, 1.55, 4.95, 90, "burger"),
        put("glow-sign", 4.5, 1.62, -0.42, 0, "burger"),
        put("wall-clock", 3.0, 1.72, -0.43),
        put("gumball-machine", 7.35, 0, 3.05),
        put("doormat", 5.25, 0.001, 5.2, 0),
        *carried(basket(big), "serving", 2.15, 3.4, 30),
    ]
    tables = diners("diner", (("cat", None), ("pig", "rabbit"), ("fox", "frog")), lambda i: basket(big if i % 2 else small), ("milkshake", "vanilla"))
    return parts + tables


def noodle_room():
    b, w = TOP + BOARD, "walnut"
    bowl = lambda i: ramen() if i % 3 != 1 else sushi()  # noqa: E731
    parts = [
        *shell("noodle"),
        put("fridge", 0, 0, 0.02, 0, "closed"),
        put("noodle-boiler", 1, 0, 0),
        put("hob", 2, 0, 0, 0, "lit"),
        put("wok", 2, HOB, 0, 12),
        put("rice", 2, HOB + 0.02, 0, 0, "fried"),
        put("hob", 3, 0, 0, 0, "lit"),
        put("stockpot", 3, HOB, 0),
        put("soup", 3, HOB + 0.21, 0, 0, "broth", 1.36),
        put("extractor", 2.5, 1.42, 0),
        put("counter", 4, 0, 0, 0, w),
        put("bamboo-steamer", 4, TOP, 0.0, 0, "open"),
        put("dumpling", 4, TOP + 0.03, 0.0, 0, "steamed", 0.85),
        put("counter", 5, 0, 0, 0, w),
        put("rice-cooker", 5, TOP, -0.08, 0, "open"),
        put("sink", 6, 0, 0, 0, "suds"),
        put("dish-rack", 7, 0, 0, 0, "full"),
        put("crate", 0, 0, 1.02, 90, "fish"),
        put("crate", 0, 0, 2.02, 90, "mushroom"),
        put("counter", 1.95, 0, 2, 180, w),
        *on_board(1.95, 2, 180, put("salmon", 0.12, b, 0.06, 90, "sliced", 0.9), put("cucumber", -0.18, b, 0.04, 80, "sticks", 0.9)),
        *[put("bar-counter", x, 0, 2, 0, w) for x in (3, 4, 5, 6)],
        *[put("bar-stool", x, 0, 2.95, 180, "noodle") for x in (3.1, 4.2, 5.3)],
        *[put("seated-guest", x, 0.326, 2.95, 180, who) for x, who in ((3.1, "pig"), (4.2, "fox"))],
        *moved(ramen(), 3.05, 1.05, 2.14, 180),
        *moved(ramen(), 4.15, 1.05, 2.14, 180),
        put("chopsticks", 3.44, 1.05, 2.2, 84),
        put("soy-set", 5.3, 1.05, 2.05, 0),
        put("lucky-cat", 6.25, 1.05, 1.95, 0, None, 0.6),
        put("staff-at-work", 1.95, 0, 1.18, 0, "chopping"),
        put("staff-at-work", 3.0, 0, 0.9, 180, "stirring"),
        put("staff-at-work", 6, 0, 0.92, 180, "washing"),
        put("bamboo-planter", 0.02, 0, 3.05),
        put("wall-picture", -0.42, 1.5, 4.95, 90, "wave"),
        put("glow-sign", 4.5, 1.62, -0.42, 0, "noodles"),
        *[put("paper-lantern", x, 2.5, 2.4, 0, c) for x, c in ((3.65, "red"), (6.5, "white"))],
        put("menu-board", 7.3, 0, 3.0, -24, "noodles"),
        put("doormat", 5.25, 0.001, 5.2, 0),
        *carried(ramen(), "serving", 2.15, 3.4, 30),
    ]
    return parts + diners("noodle", (("bear", "rabbit"), ("cat", None), ("frog", "bear")), bowl, ("mug", "tea"))


def harbour_room():
    b, w = TOP + BOARD, "navy"
    parts = [
        *shell("harbour"),
        put("fridge", 0, 0, 0.02, 0, "closed"),
        put("fryer", 1, 0, 0, 0, "frying"),
        put("fryer", 2, 0, 0, 0, "raised"),
        put("extractor", 1.5, 1.42, 0),
        put("counter", 3, 0, 0, 0, w),
        put("mixing-bowl", 2.86, TOP, -0.05, 0, "batter"),
        put("fish", 3.2, TOP, 0.2, 60, "battered"),
        put("hob", 4, 0, 0, 0, "lit"),
        put("saucepan", 4, HOB, 0, 14),
        put("soup", 4, HOB + 0.115, 0, 0, "pea", 1.0),
        put("sink", 5, 0, 0, 0, "suds"),
        put("dish-rack", 6, 0, 0, 0, "full"),
        put("crate", 7, 0, 0, 0, "fish"),
        put("crate", 0, 0, 1.02, 90, "potato"),
        put("crate", 0, 0, 2.02, 90, "lemon"),
        put("counter", 2, 0, 2, 180, w),
        *on_board(2, 2, 180, put("fish", 0.02, b, 0.1, 180, "whole", 0.95)),
        put("counter", 3, 0, 2, 180, w),
        *on_board(3, 2, 180, put("chips", 0.08, b, 0.02, 0, "raw"), put("lemon", -0.2, b, 0.04, 0, "wedges", 0.7)),
        put("pass", 4, 0, 2, 0, "navy"),
        *moved(fish_and_chips(), 4, TOP + 0.004, 2.06),
        put("pass", 5, 0, 2, 0, "navy"),
        *moved(fish_and_chips(), 4.95, TOP + 0.004, 2.06),
        put("staff-at-work", 2.0, 0, 1.18, 0, "chopping"),
        put("staff-at-work", 4.0, 0, 0.9, 180, "stirring"),
        put("staff-at-work", 5, 0, 0.92, 180, "washing"),
        *carried(fish_and_chips(), "serving", 2.55, 3.35, 32),
        put("lifebuoy", 3.0, 1.62, -0.43),
        put("glow-sign", 5.0, 1.62, -0.42, 0, "fish"),
        put("ship-wheel", -0.43, 1.5, 4.95, 90),
        put("fish-plaque", -0.43, 1.6, 3.05, 90),
        put("perched-gull", 0.0, 0, 2.95, 40),
        put("menu-board", 7.3, 0, 3.0, -24, "fish"),
        put("doormat", 5.25, 0.001, 5.2, 0),
    ]
    return parts + diners("harbour", (("frog", "pig"), ("rabbit", None), ("cat", "bear")), lambda i: fish_and_chips(), ("tumbler", "lemonade"))


def centred(parts):
    # The viewer opens on the first clip, so somebody at work leads.
    parts = sorted(parts, key=lambda p: p["id"] != "cook-staff-at-work")
    return moved(parts, -(WIDE - 1) / 2, 0, -(DEEP - 1) / 2)




FLAT, LOW = (18, 42), (24, 16)

# id: name, then states as (id, name, description, parts, view). One dish or place each.
RECIPES = {
    "cook-restaurant": ("Restaurants on the grid", [
        ("breakfast", "Breakfast café", "Chefs chop avocado, scramble eggs and press oranges behind the pass while the first tables tuck in. Eight tiles by six, open at the front and side.", lambda: centred(breakfast_room()), (24, 38)),
        ("trattoria", "Trattoria", "Pizza from a wood-fired oven, soup on the hob and checked tablecloths.", lambda: centred(trattoria_room()), (24, 38)),
        ("diner", "Burger diner", "Patties on the grill, shakes at the bar and a jukebox by the wall.", lambda: centred(diner_room()), (24, 38)),
        ("noodle", "Noodle bar", "Broth, dumplings and sushi served over a walnut bar.", lambda: centred(noodle_room()), (24, 38)),
        ("harbour", "Fish bar", "Fish and chips from two fryers, eaten off barrel tables.", lambda: centred(harbour_room()), (24, 38)),
    ]),
    "cook-breakfast-steps": ("Cooking breakfast, step by step", [
        ("gather", "1. Gather", "Bread, avocados, mushrooms, eggs and oranges from their crates.", gather, (12, 34)),
        ("chop", "2. Chop", "Left to right: a whole avocado, halved, then mashed and sliced. The last board has a mushroom before and after.", chop, (10, 40)),
        ("toast", "3. Toast", "Slice the loaf, toast it, then spread the avocado and scatter chilli.", toast_steps, (10, 34)),
        ("whisk", "4. Whisk", "Crack the eggs, whisk them, and set out butter and seasoning.", egg_steps, (10, 38)),
        ("fry", "5. Fry", "Eggs poured, setting and done. Then mushrooms raw and browned in butter.", fry, (10, 44)),
        ("juice", "6. Juice", "Halve the oranges, pull the lever and fill a glass.", juice, (12, 32)),
        ("plate", "7. Plate", "Toast first, then eggs, then mushrooms, with juice alongside.", plating, (12, 36)),
        ("wash", "8. Wash up", "Scraps in the bin, plates through the suds and onto the rack.", washing, (14, 36)),
    ]),
    "cook-avocado-breakfast": ("Avocado toast breakfast", [
        ("served", "Served", "Avocado toast with chilli, scrambled eggs, buttered mushrooms and a glass of orange juice.", lambda: [*breakfast(), put("tumbler", 0.39, 0, -0.13, 0, "orange"), put("cutlery", -0.41, 0, 0.0)], FLAT),
        ("plate-only", "Plate only", "The food and plate, to carry as one.", breakfast, FLAT),
    ]),
    "cook-burger": ("Burger, layer by layer", [
        ("classic", "Classic", "Lettuce, patty, melted cheese, tomato and red onion in a sesame bun. Each layer rests at the `top` socket of the one below.", lambda: burger(*CLASSIC), LOW),
        ("apart", "Taken apart", "The same seven layers with 7 cm of air between them.", lambda: burger(*CLASSIC, gap=0.07), (24, 12)),
        ("cheeseburger", "Cheeseburger", "Just the patty and cheese.", lambda: burger("base", "patty", "cheese", "crown"), LOW),
        ("double", "Double bacon", "Two patties, two slices of cheese and crisp bacon.", lambda: burger("base", "lettuce", "patty", "cheese", "patty", "cheese", "bacon", "gherkin", "crown"), (24, 14)),
        ("breakfast", "Breakfast bun", "Bacon, cheese and a fried egg.", lambda: burger("base", "bacon", "patty", "cheese", "egg", "crown"), LOW),
    ]),
    "cook-topped-pizza": ("Pizza, topped and baked", [
        ("pepperoni", "Pepperoni", "A baked base with crisp pepperoni. Toppings are separate, so any mix works.", lambda: pizza(("pepperoni", "baked")), (20, 50)),
        ("margherita", "Margherita", "Torn mozzarella and basil.", lambda: pizza(("pizza-topping", "margherita")), (20, 50)),
        ("garden", "Garden", "Mushroom, pepper and olives.", lambda: pizza(("pizza-topping", "veg")), (20, 50)),
        ("hawaiian", "Ham and pineapple", "Ham squares and pineapple.", lambda: pizza(("pizza-topping", "ham-and-pineapple")), (20, 50)),
        ("boxed", "In a box", "Pepperoni with basil in an open takeaway box.", lambda: pizza(("pepperoni", "baked"), ("basil", "leaves"), box=True), (20, 42)),
    ]),
    "cook-pasta-bowl": ("Bowl of spaghetti", [
        ("tomato", "Tomato", "Spaghetti with tomato sauce and basil.", lambda: pasta("tomato"), (20, 40)),
        ("bolognese", "Bolognese", "Spaghetti with meat sauce.", lambda: pasta("bolognese"), (20, 40)),
        ("pesto", "Pesto", "Spaghetti with green pesto and pine nuts.", lambda: pasta("pesto"), (20, 40)),
        ("carbonara", "Carbonara", "Spaghetti in a creamy sauce with crisp bacon.", lambda: pasta("carbonara"), (20, 40)),
    ]),
    "cook-ramen": ("Bowl of ramen", [(None, None, "Noodles in broth with pork, egg, fish cake, seaweed and spring onion.", ramen, (16, 48))]),
    "cook-sushi-plate": ("Sushi board", [(None, None, "Salmon nigiri and inside-out rolls with wasabi and ginger.", sushi, (22, 38))]),
    "cook-salad-bowl": ("Garden salad", [(None, None, "Lettuce, tomato, cucumber, onion and olives in a bowl.", salad, (20, 42))]),
    "cook-taco-plate": ("Three tacos", [(None, None, "Crisp shells filled with mince, lettuce and tomato.", tacos, (22, 36))]),
    "cook-steak-dinner": ("Steak and chips", [(None, None, "A medium steak with butter, chips and broccoli.", steak_dinner, FLAT)]),
    "cook-fish-and-chips": ("Fish and chips", [(None, None, "Battered fish over chips, with lemon and ketchup.", fish_and_chips, FLAT)]),
    "cook-roast-chicken": ("Roast chicken", [(None, None, "A whole bird on a tray with potatoes and carrots.", roast, (24, 36))]),
    "cook-hot-dog": ("Hot dog", [(None, None, "A grilled sausage in a split bun with ketchup and mustard.", lambda: hot_dog("ketchup", "mustard"), (24, 30))]),
    "cook-fry-up": ("Fry-up", [(None, None, "Fried egg, bacon, sausage, tomato and mushrooms.", fry_up, (18, 46))]),
    "cook-pancake-stack": ("Pancake stack", [
        ("syrup", "Syrup and butter", "Four pancakes with syrup running down the sides.", lambda: pancakes("syrup"), (22, 26)),
        ("berries", "Berries and cream", "Four pancakes with cream, strawberries and blueberries.", lambda: pancakes("berries"), (22, 30)),
        ("chocolate", "Chocolate and banana", "Four pancakes with chocolate sauce and banana.", lambda: pancakes("chocolate"), (22, 28)),
    ]),
    "cook-layer-cake": ("Layer cake", [
        ("strawberry", "Strawberry", "Two sponges with pink frosting and halved strawberries.", lambda: cake("strawberry", "strawberries"), (24, 26)),
        ("birthday", "Birthday", "Vanilla frosting and five lit candles.", lambda: cake("vanilla", "candles"), (24, 22)),
        ("chocolate", "Chocolate cherry", "Three layers of chocolate frosting under a ring of cherries.", lambda: cake("chocolate", "cherries", 3), (24, 22)),
    ]),
    "cook-fruit-pie": ("Baked pie", [
        ("cherry", "Cherry", "A baked lattice over glossy cherries, in its dish.", lambda: pie("cherry"), (22, 38)),
        ("apple", "Apple", "Spiced apple under a lattice.", lambda: pie("apple"), (22, 38)),
        ("blueberry", "Blueberry", "Dark berries under a lattice.", lambda: pie("blueberry"), (22, 38)),
        ("pumpkin", "Pumpkin", "Spiced pumpkin in an open crust.", lambda: pie("pumpkin", None), (22, 38)),
    ]),
    "cook-ice-cream-cones": ("Ice cream cone", [
        ("triple", "Three scoops", "Strawberry, vanilla and mint on one cone.", lambda: cone("strawberry", "vanilla", "mint"), (20, 8)),
        ("single", "One scoop", "A single scoop of chocolate.", lambda: cone("chocolate"), (20, 10)),
    ]),
}


def recipe(dest, key):
    from cook import CREDIT, SET, look

    name, states = RECIPES[key]
    first = states[0]
    info = {
        "id": key,
        "name": name,
        **classification(key, recipe=True),
        "origin": "original",
        "scale": "Metres, Y up, on a 1 m grid.",
        "credit": CREDIT + ". Individual models retain their credits.",
        "license": "CC0-1.0",
        "createdFor": SET,
        "source": "builders/models/cook_scenes.py",
        "provenance": "Arranged by Claude for Model Kit from its own models.",
        "description": first[2],
        "preview": look(first[4]),
        "parts": first[3](),
    }
    if first[0]:
        info["defaultState"] = first[0]
        info["states"] = [{"id": s, "name": label, "description": text, "preview": look(view), **({"parts": parts()} if i else {})} for i, (s, label, text, parts, view) in enumerate(states)]
    folder = dest / key
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "recipe.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
    print(folder / "recipe.json")

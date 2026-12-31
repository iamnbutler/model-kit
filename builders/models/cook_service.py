"""Front desk, signs, orders, rewards, deliveries and cleaning for the cooking game set.

Standing props rest on Y = 0. Wall props have their back at Z = 0. Everything faces +Z.
"""

from cook import entry
from cook_effects import puff_ball, puffs
from cook_gadgets import FORWARD, ON_SIDE, chrome, coat, gauge, ink, panel, puck, taper
from cook_paint import CHERRY, INK, OAK, TEAL, brass, enamel, timber, tint
from cook_shapes import Random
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
    rounded,
    shade,
    sin,
    spin,
    tau,
    unit,
)

PAPER, CARD, GOLD, CHALK, SLATE = "fbf3dc", "c99a62", "f4b93c", "f6efdc", "2c3b3a"
CALM, WAITING, URGENT = "5fae4c", "f0a92e", "d8392f"


def star(r, k=0.45, n=5, turn=0.0):
    a = np.arange(2 * n) * pi / n + turn
    q = np.where(np.arange(2 * n) % 2 == 0, r, r * k)
    return np.column_stack((q * np.sin(a), q * np.cos(a)))


# Order icons, drawn once and reused on tickets, boards and screens.


def burger(a, x, y, k, ink_=None):
    """A burger about two units of k wide. ink_ draws it in one chalk colour."""
    c = lambda q: ink_ or q  # noqa: E731
    dome = [(x + k * cos(t), y + 0.16 * k + 0.72 * k * sin(t)) for t in np.linspace(0, pi, 20)]
    if ink_:
        w = 0.13 * k
        a.line([*dome, dome[0]], ink_, w)
        a.line([(x - k * 1.02 + 2.04 * k * i / 8, y - 0.06 * k + 0.075 * k * (-1) ** i) for i in range(9)], ink_, w)
        a.line([(x - 0.9 * k, y - 0.32 * k), (x + 0.9 * k, y - 0.32 * k)], ink_, w * 1.7)
        a.line([(x - 0.92 * k, y - 0.6 * k), (x + 0.92 * k, y - 0.6 * k), (x + 0.8 * k, y - 0.82 * k), (x - 0.8 * k, y - 0.82 * k), (x - 0.92 * k, y - 0.6 * k)], ink_, w)
        for i in (-1, 0, 1):
            a.line([(x + 0.36 * k * i, y + (0.52 if i else 0.64) * k), (x + 0.36 * k * i + 0.07 * k, y + (0.5 if i else 0.62) * k)], ink_, w * 0.8)
        return a
    a.poly(dome, c("dd9138"))
    a.rect(x, y + 0.08 * k, 2.1 * k, 0.2 * k, c("6fae3c"), 0.1 * k)
    a.rect(x, y - 0.1 * k, 1.94 * k, 0.17 * k, c("f3bf3a"), 0.05 * k)
    a.rect(x, y - 0.33 * k, 1.98 * k, 0.3 * k, c("6b3a22"), 0.13 * k)
    a.rect(x, y - 0.63 * k, 1.9 * k, 0.32 * k, c("dd9138"), 0.13 * k)
    for i in (-1, 0, 1):
        a.oval(x + 0.4 * k * i, y + (0.52 if i else 0.68) * k, 0.07 * k, 0.045 * k, c("fbe6b0"))
    return a


def pizza(a, x, y, k, ink_=None):
    tip, lo, hi = (x, y - 0.95 * k), (x - 0.8 * k, y + 0.62 * k), (x + 0.8 * k, y + 0.62 * k)
    crust = [(x + 0.86 * k * sin(t), y + 0.6 * k + 0.24 * k * cos(t)) for t in np.linspace(-pi / 2, pi / 2, 12)]
    spots = ((-0.3, 0.3, 0.17), (0.26, 0.18, 0.17), (-0.02, -0.28, 0.15))
    if ink_:
        w = 0.13 * k
        a.line([lo, tip, hi], ink_, w).line([*crust, (x + 0.86 * k, y + 0.44 * k), (x - 0.86 * k, y + 0.44 * k), crust[0]], ink_, w)
        for u, v, q in spots:
            a.line([(x + u * k + q * k * cos(t), y + v * k * 0.8 + q * k * sin(t)) for t in np.linspace(0, tau, 13)], ink_, w * 0.75)
        return a
    a.poly([lo, tip, hi], "f5c451").poly([*crust, hi, lo], "cf8436").rect(x, y + 0.55 * k, 1.7 * k, 0.16 * k, "cf8436", 0.08 * k)
    for u, v, q in spots:
        a.oval(x + u * k, y + v * k, q * k, q * k, "c23b28")
    a.oval(x + 0.05 * k, y + 0.34 * k, 0.09 * k, 0.05 * k, "5a9a35").oval(x - 0.1 * k, y - 0.02 * k, 0.08 * k, 0.05 * k, "5a9a35")
    return a


def noodles(a, x, y, k, ink_=None):
    bowl = [(x + 0.95 * k * cos(t), y + 0.02 * k + 0.85 * k * sin(t)) for t in np.linspace(pi, tau, 18)]
    if ink_:
        w = 0.13 * k
        a.line([*bowl, bowl[0]], ink_, w).line([(x - 0.4 * k, y - 0.9 * k), (x + 0.4 * k, y - 0.9 * k)], ink_, w)
        for i in range(3):
            q = x + (i - 1) * 0.42 * k
            a.line([(q + 0.09 * k * sin(3.4 * t), y + 0.2 * k + 0.62 * k * t) for t in np.linspace(0, 1, 9)], ink_, w * 0.8)
        return a.line([(x + 0.2 * k, y + 0.12 * k), (x + 1.05 * k, y + 0.95 * k)], ink_, w * 0.8)
    a.line([(x + 0.1 * k, y + 0.05 * k), (x + 0.8 * k, y + 1.02 * k)], "8a4a2a", 0.09 * k).line([(x + 0.3 * k, y + 0.05 * k), (x + 1.0 * k, y + 0.92 * k)], "8a4a2a", 0.09 * k)
    for i in range(5):
        a.oval(x + (i - 2) * 0.32 * k, y + 0.06 * k, 0.24 * k, 0.2 * k, ("f4d27a", "eabf5c")[i % 2])
    a.oval(x - 0.36 * k, y + 0.2 * k, 0.24 * k, 0.16 * k, "fff8e6").oval(x - 0.36 * k, y + 0.2 * k, 0.12 * k, 0.09 * k, "f29a2e")
    return a.poly(bowl, "b7323a").rect(x, y - 0.0 * k, 2.02 * k, 0.14 * k, "d24a48", 0.07 * k).rect(x, y - 0.86 * k, 0.8 * k, 0.16 * k, "8f2028", 0.05 * k)


def fish(a, x, y, k, ink_=None):
    t = np.linspace(0, tau, 28)
    body = np.column_stack((x - 0.12 * k + 0.78 * k * np.cos(t), y + 0.42 * k * np.sin(t)))
    tail = [(x + 0.5 * k, y), (x + 1.02 * k, y + 0.44 * k), (x + 0.86 * k, y), (x + 1.02 * k, y - 0.44 * k)]
    if ink_:
        w = 0.13 * k
        a.line([tuple(q) for q in body], ink_, w).line([*tail, tail[0]], ink_, w).line([(x - 0.4 * k, y + 0.34 * k), (x - 0.28 * k, y), (x - 0.4 * k, y - 0.34 * k)], ink_, w * 0.8)
        a.oval(x - 0.6 * k, y + 0.1 * k, 0.085 * k, 0.085 * k, ink_)
        for i in range(2):
            a.line([(x + (0.02 + 0.26 * i) * k, y + 0.16 * k), (x + (0.12 + 0.26 * i) * k, y), (x + (0.02 + 0.26 * i) * k, y - 0.16 * k)], ink_, w * 0.7)
        return a
    a.poly(tail, "3f7f9a").poly([tuple(q) for q in body], "5fa6bd").oval(x - 0.12 * k, y - 0.16 * k, 0.6 * k, 0.2 * k, "d3ecec")
    return a.oval(x - 0.6 * k, y + 0.1 * k, 0.11 * k, 0.11 * k, "fffaf0").oval(x - 0.62 * k, y + 0.1 * k, 0.055 * k, 0.055 * k, "26303a").line([(x - 0.36 * k, y + 0.26 * k), (x - 0.27 * k, y), (x - 0.36 * k, y - 0.26 * k)], "3f7f9a", 0.07 * k)


def drink(a, x, y, k, c="b7323a"):
    a.line([(x + 0.12 * k, y + 0.5 * k), (x + 0.4 * k, y + 1.05 * k)], "f4f1e6", 0.12 * k)
    return a.poly([(x - 0.52 * k, y + 0.66 * k), (x + 0.52 * k, y + 0.66 * k), (x + 0.36 * k, y - 0.9 * k), (x - 0.36 * k, y - 0.9 * k)], c).rect(x, y + 0.62 * k, 1.2 * k, 0.18 * k, "f4f1e6", 0.06 * k)


ICONS = {"burger": burger, "pizza": pizza, "noodles": noodles, "fish": fish}


# Orders


def ticket_face(state, icon="burger", w=0.15, h=0.24):
    """A paper slip: a dish, two sides and a patience bar along the top."""
    c, full = {"new": (CALM, 1.0), "half": (WAITING, 0.55), "late": (URGENT, 0.2)}[state]
    a = Art(w, h, 2200)
    a.rect(0, h / 2 - 0.028, w * 0.84, 0.022, "c9bfa4", 0.011)
    long = w * 0.84 * full
    a.rect(-w * 0.42 + long / 2, h / 2 - 0.028, long, 0.022, c, min(0.011, long / 2))
    ICONS[icon](a, 0, 0.014, 0.036)
    for i, q in enumerate((drink, None)):
        x = (i - 0.5) * 0.066
        a.oval(x, -0.066, 0.0265, 0.0265, "efe2bf")
        if q:
            q(a, x, -0.067, 0.0155)
        else:
            for j in range(5):
                a.line([(x + (j - 2) * 0.0055, -0.078), (x + (j - 2) * 0.0075, -0.052 + 0.003 * (j % 2))], "e3a02c", 0.0045)
    return a.line([(-0.045, -0.103), (0.045, -0.103)], "d8c9a0", 0.0035)


def slip(m, state="new", icon="burger", w=0.15, h=0.24):
    """A slip hanging from its top edge at the origin, with a torn foot and a slight curl."""
    a = ticket_face(state, icon, w, h)

    def paint(s):
        c = shade(s.fill(PAPER), 0.025 * noise(s.p, 26, 2) - 0.05 * ease(-0.2, -0.24, s.y))
        c = np.where((s.m[:, 2] > 0)[:, None], a.over(c, s.x, s.y + h / 2), lay(c, "d9c9a0", 0.4))
        return lay(c, "e2b7a4", 0.45 * (state == "late") * ease(0.06, 0.075, np.abs(s.x)))

    n = 12
    x = np.linspace(-w / 2, w / 2, n + 1)
    t = np.linspace(0, 1, 6)
    rows = []
    for q in t:
        y = -h * q + (0.006 * (np.arange(n + 1) % 2) if q == 1 else 0)
        rows.append(np.column_stack((x, np.broadcast_to(y, x.shape), 0.003 + 0.02 * q**2 + 0.006 * (x / w) ** 2 * 4 * q)))
    front = np.array(rows)[::-1]
    m.grid(front, paint, density=1.2, mat="matt")
    m.grid(front - (0, 0, 0.0025), paint, flip=True, density=0.5, mat="matt")


@entry("cook-order-ticket", "Order ticket", (10, 6), new="A fresh burger order with a full green bar. It hangs from its top edge.", half="The bar is amber and half gone.", late="Only a red stub is left, and the paper is starting to scorch.")
def order_ticket(state):
    m = Piece(512, ao=0.02, mat="matt")
    slip(m, state)
    return m


@entry("cook-ticket-rail", "Ticket rail", (12, 8), "A 1 m steel rail with three orders in its grip. The back is at Z = 0. Hang more tickets from the ticket-1 to ticket-5 sockets.")
def ticket_rail():
    m = Piece((1024, 512), ao=0.05, mat="satin")
    m.box((0, -0.052, 0.016), (1.0, 0.052, 0.032), chrome(), 0.007, mat="steel")
    m.tube([(-0.485, -0.024, 0.034), (0.485, -0.024, 0.034)], 0.013, chrome(), 9, mat="steel", smooth=False)
    for k in (-1, 1):
        m.pillow((k * 0.485, -0.036, 0.018), (0.045, 0.072, 0.05), coat(CHERRY, 2), n=14, rows=7, square=0.7, puff=0.7, mat="gloss")
        puck(m, (k * 0.485, 0, 0.042), 0.011, 0.006, brass(), n=10, mat="brass")
    for x, icon, state, tilt in ((-0.36, "burger", "late", -2), (-0.18, "pizza", "half", 1.5), (0.18, "noodles", "new", -1)):
        with m.at((x, -0.028, 0.026), spin(roll=tilt)):
            slip(m, state, icon)
    for i in range(5):
        m.socket(f"ticket-{i + 1}", (-0.36 + 0.18 * i, -0.028, 0.026))
    return m


@entry("cook-order-bubble", "Order bubble", (12, 6), calm="A speech bubble with a full green rim. Put a dish at the dish socket. The pivot is the tip of the tail.", waiting="The rim is amber and half gone.", urgent="A red stub of rim is left and the bubble shakes.")
def order_bubble(state):
    c, full = {"calm": (CALM, 1.0), "waiting": (WAITING, 0.55), "urgent": (URGENT, 0.2)}[state]
    m = Piece(512, ao=0.03, mat="satin")
    w, h, cy = 0.62, 0.54, 0.41
    hot = state == "urgent"

    def draw():
        body = rounded(w, h, 0.17, 7)
        with m.at((0, cy, 0), FORWARD):
            m.prism(body, [(0.02, -0.045), (0.004, -0.032), (0, -0.012), (0, 0.012), (0.004, 0.032), (0.02, 0.045)], lambda s: shade(s.fill("fffaf0"), 0.02 * noise(s.p, 6, 1)), top=True, density=0.7)
        # The tail grows out of the underside.
        k = np.array([(-0.09, cy - h / 2 + 0.03), (-0.02, 0.012), (0.0, 0.0), (0.022, 0.012), (0.07, cy - h / 2 + 0.03)])
        point = np.column_stack((k, np.full(5, 0.026)))
        base = np.array([(-0.09 + 0.16 * q, cy - h / 2 + 0.03, 0.026) for q in np.linspace(0, 1, 5)])
        m.grid(np.array([point, base]), "fffaf0", density=0.6)
        m.grid(np.array([point, base]) - (0, 0, 0.052), "f1e6cf", flip=True, density=0.5)
        m.grid(np.array([point - (0, 0, 0.052), point]), "f6ecd6", density=0.5)
        # Patience runs round the rim from the top, clockwise.
        loop = rounded(w - 0.07, h - 0.07, 0.14, 9)
        loop = np.vstack((loop, loop[:1]))
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]
        L = d[-1]

        def along(q):
            q = np.asarray(q) * L
            return np.column_stack((np.interp(q, d, loop[:, 0]), -np.interp(q, d, loop[:, 1])))

        dense = np.linspace(0, 1, 400)
        start = dense[np.argmin(np.linalg.norm(along(dense) - (0, (h - 0.07) / 2), axis=1))]
        clock = -1 if along((start + 0.02) % 1)[0, 0] < 0 else 1
        n = 40
        for lo, hi, tone, z, r in ((0, 1, "e3d6b8", 0.043, 0.0125), (0, full, c, 0.048, 0.0165)):
            q = (start + clock * np.linspace(lo, hi, max(4, round(n * (hi - lo))) + 1)) % 1
            p = along(q)
            path = np.column_stack((p[:, 0], p[:, 1] + cy, np.full(len(p), z)))
            m.tube(path if hi < 1 else path[:-1], r, lambda s, tone=tone: lay(s.fill(tone), tint(tone, 0.3), 0.6 * ease(0.2, 1, s.n[:, 1])), 7, smooth=False, closed=hi == 1, density=0.6, mat="gloss" if tone == c else "satin")

    if hot:
        with m.joint("Bubble"):
            draw()
            m.socket("dish", (0, cy, 0.075))
        m.clip("Shake", {"Bubble": {"rotation": [(0.06 * i, 0, 0, (0, 7, -6, 5, -4, 2, 0, 0, 0, 0, 0, 0, 0)[i]) for i in range(13)], "scale": [(0, 1, 1, 1), (0.1, 1.06, 1.06, 1.06), (0.36, 1, 1, 1), (0.72, 1, 1, 1)]}})
    else:
        draw()
        m.socket("dish", (0, cy, 0.075))
    return m


@entry("cook-order-tablet", "Order tablet", (20, 18), "A touchscreen in an oak frame on a teal stand. The screen lists four dishes with the first two ticked.")
def order_tablet():
    m = Piece(512, ao=0.05, mat="gloss")
    m.slab((0, 0, 0), (0.24, 0.024, 0.2), coat("2f8a80", 1), r=0.06, b=0.01, soft=2, seg=5)
    m.tube([(0, 0.02, -0.03), (0, 0.1, -0.03), (0, 0.17, -0.01)], [0.034, 0.026, 0.024], coat("2f8a80", 2), 12, steps=2, ends=(False, False))
    tilt = spin(pitch=-24)
    screen = Art(0.37, 0.24, 1800).rect(0, 0, 0.37, 0.24, "2a4a4c").rect(0, 0.094, 0.37, 0.052, "f2b33d")
    screen.text("ORDERS", 0, 0.095, 0.026, "4a2a1a", bold=2.0, space=3.6)
    for i, (icon, done) in enumerate((("burger", True), ("pizza", True), ("noodles", False), ("fish", False))):
        x, y = (-0.092 if i % 2 == 0 else 0.092), (0.026 if i < 2 else -0.066)
        screen.rect(x, y, 0.166, 0.078, "f7edd4" if not done else "cfe3b8", 0.014)
        ICONS[icon](screen, x - 0.036, y, 0.026)
        if done:
            screen.line([(x + 0.024, y - 0.002), (x + 0.038, y - 0.016), (x + 0.062, y + 0.018)], CALM, 0.011)
        else:
            screen.oval(x + 0.043, y, 0.017, 0.017, "d8c9a0")
    with m.at((0, 0.235, 0.0), tilt):
        with m.at((0, 0, -0.02), FORWARD):
            m.slab((0, 0, 0), (0.43, 0.03, 0.3), timber(OAK, seed=4), r=0.03, b=0.008, soft=2, seg=4, mat="satin")
        panel(m, (0, 0, 0.0085), (0.38, 0.25, 0.004), lambda s: screen.over(s.fill("22302f"), s.x, -s.z), r=0.014, b=0.001, mat="glow", density=1.7)
        puck(m, (0, -0.137, 0.0085), 0.0075, 0.004, brass(), n=10, mat="brass")
    return m


@entry("cook-service-bell", "Service bell", (24, 24), "A brass call bell on a cherry base. The Ring clip presses the button and shakes the dome.")
def service_bell():
    m = Piece(256, ao=0.04, mat="brass")
    m.lathe([(0, 0), (0.106, 0), (0.114, 0.01), (0.108, 0.026), (0.086, 0.034), (0, 0.036)], 32, coat(CHERRY, 5), mat="gloss")
    m.lathe([(0.112, 0.004), (0.1165, 0.01), (0.112, 0.016)], 32, brass())
    with m.joint("Dome", (0, 0.04, 0)):
        glint = lambda s: lay(brass()(s), "fff0b8", 0.6 * ease(0.35, 0.05, np.abs(s.a + 0.6)) * ease(0.05, 0.075, s.y) * ease(0.115, 0.1, s.y))  # noqa: E731
        m.lathe([(0.094, 0.04), (0.098, 0.044), (0.096, 0.056), (0.088, 0.08), (0.068, 0.104), (0.04, 0.12), (0.014, 0.126), (0, 0.127)], 28, glint, density=1.2)
        m.lathe([(0, 0.052), (0.086, 0.05), (0.094, 0.04)], 28, "7d4d18", density=0.4)
    with m.joint("Button", (0, 0.126, 0)):
        m.lathe([(0.013, 0.12), (0.013, 0.142), (0.022, 0.147), (0.023, 0.156), (0.015, 0.163), (0, 0.164)], 14, chrome(), mat="steel")
    m.clip("Ring", {"Button": {"translation": [(0, 0, 0, 0), (0.05, 0, -0.012, 0), (0.12, 0, 0, 0), (0.7, 0, 0, 0)]}, "Dome": {"rotation": [(0, 0, 0, 0), (0.06, 0, 0, 0), *[(0.06 + 0.06 * i, 0, 3.2 * cos(i * 2.2) * 0.72**i, 4.2 * (-1) ** i * 0.76**i) for i in range(1, 10)], (0.7, 0, 0, 0)]}})
    return m


@entry("cook-till", "Shop till", (22, 20), closed="An old teal till with brass trim and round keys. The Open clip rings up the price and slides the drawer out.", open="The drawer is out, with notes and coins in the tray.")
def till(state):
    m = Piece((1024, 512), ao=0.08, mat="gloss")
    teal = coat(TEAL, 6)
    w = 0.52
    # Drawer case, then the stepped body seen from the side.
    m.slab((0, 0, -0.01), (w + 0.04, 0.026, 0.46), timber("7a4630", seed=2), r=0.02, b=0.008, mat="satin")
    m.box((0, 0.024, -0.02), (w, 0.112, 0.42), teal, 0.012, bottom=False)
    side = np.array([(-0.13, 0.19), (-0.13, -0.21), (-0.42, -0.21), (-0.44, -0.18), (-0.44, -0.07), (-0.405, -0.03), (-0.255, 0.012), (-0.205, 0.14), (-0.185, 0.18)])
    with m.at((-w / 2, 0, 0), ON_SIDE):
        m.prism(side, [(0.01, 0), (0, 0.01), (0, w - 0.01), (0.01, w)], teal)
    for k in (-1, 1):
        with m.at((k * (w / 2 - 0.006) - 0.007, 0, 0), ON_SIDE):
            m.prism(np.array([(x - 0.006, z) for x, z in side]) * 1.0, [(0.004, -0.003), (0, 0), (0, 0.014), (0.004, 0.017)], brass(), mat="brass")
    # Keys in three rows on the sloping bank.
    slope = V(0, 0.255, 0.012), V(0, 0.205, 0.14)
    down = slope[1] - slope[0]
    out = unit(np.cross(V(1, 0, 0), down)) * -1
    out = out if out[1] > 0 else -out
    R = np.column_stack((V(1, 0, 0), unit(np.cross(out, V(1, 0, 0))), out))
    key = m.part()
    key.lathe([(0.0215, 0), (0.0205, 0.0135), (0.018, 0.017)], 10, brass(), R=FORWARD, mat="brass", density=0.8)
    cap = m.part()
    cap.lathe([(0.018, 0.0165), (0, 0.014)], 10, lambda s: lay(s.fill("ffffff"), "cfc7b4", 0.5 * ease(0.012, 0.018, s.r)), R=FORWARD, density=1.0)
    with m.joint("Keys", slope[0] + down * 0.5):
        for r in range(3):
            for i in range(6):
                at = slope[0] + down * (0.17 + 0.31 * r) + V(-0.17 + 0.056 * i + 0.014 * (r % 2), 0, 0) + out * 0.002
                m.place(key, at, R)
                m.place(cap, at, R, tint=("d9564c" if (i, r) == (5, 2) else "8fbf6a" if (i, r) == (5, 1) else "f3c35a" if (i, r) == (5, 0) else "fff6e0"))
    # Price window.
    price = Art(0.34, 0.1).rect(0, 0, 0.34, 0.1, "fbf0d2")
    for i, d in enumerate("12.50"):
        x = -0.11 + 0.056 * i - 0.014 * (i > 2)
        price.text(d, x, 0 if d != "." else -0.0, 0.056, "3a2a2a" if i < 3 else CHERRY, bold=1.7)
    with m.joint("Price", (0, 0.42, -0.06)):
        m.box((0, 0.43, -0.12), (0.4, 0.13, 0.1), teal, 0.014)
        panel(m, (0, 0.495, -0.0705), (0.37, 0.105, 0.006), brass(), r=0.014, b=0.003, mat="brass")
        panel(m, (0, 0.495, -0.066), (0.335, 0.078, 0.003), lambda s: price.over(s.fill("fbf0d2"), s.x, -s.z), r=0.008, b=0.001, density=1.6, mat="glow")
        m.lathe([(0.03, 0.556), (0.024, 0.568), (0.03, 0.58), (0.022, 0.6), (0, 0.606)], 11, brass(), at=(0, 0, -0.12), mat="brass")
    badge = Art(0.12, 0.06).poly([tuple(q) for q in star(0.024)], "7a4a16")
    panel(m, (0, 0.34, -0.052), (0.2, 0.06, 0.008), brass(), r=0.028, b=0.003, R=spin(pitch=-14), art=badge, mat="brass", density=1.3)
    # Crank.
    with m.joint("Crank", (w / 2, 0.3, -0.08)):
        with m.at((w / 2, 0.3, -0.08)):
            m.lathe([(0.026, 0), (0.026, 0.014), (0.016, 0.022), (0, 0.022)], 12, brass(), R=ON_SIDE, mat="brass")
            m.tube([(0.014, 0, 0), (0.032, -0.03, 0.03), (0.034, -0.075, 0.075)], 0.0085, brass(), 8, mat="brass", steps=2)
            m.lathe([(0, 0), (0.013, 0.002), (0.0185, 0.014), (0.016, 0.034), (0.02, 0.046), (0, 0.05)], 11, ink(), at=(0.03, -0.078, 0.078), R=ON_SIDE)

    def drawer(d=0.0):
        with m.at((0, 0, d)):
            m.box((0, 0.036, 0.186), (w - 0.03, 0.092, 0.028), coat("2a7f77", 8), 0.008)
            m.box((0, 0.05, 0.198), (w - 0.09, 0.064, 0.008), teal, 0.005)
            m.lathe([(0.032, 0), (0.031, 0.012), (0.022, 0.024), (0, 0.03)], 14, brass(), at=(0, 0.088, 0.204), R=FORWARD, mat="brass", shape=lambda a, r, y: (r * np.sin(a) * 1.7, y, r * np.cos(a) * 0.8))
            for x in (-w / 2 + 0.035, w / 2 - 0.035):
                m.box((x, 0.04, 0.02), (0.012, 0.058, 0.31), timber("b98a56", along="z", seed=3), 0.003, mat="satin")
            m.box((0, 0.04, 0.02), (w - 0.07, 0.01, 0.31), timber("b98a56", along="z", seed=4), 0.002, bottom=False, mat="satin")
            m.box((0, 0.048, 0.055), (w - 0.08, 0.034, 0.01), timber("a97a48", seed=5), 0.002, mat="satin", bottom=False)
            for x in (-0.07, 0.07):
                m.box((x, 0.048, 0.02), (0.01, 0.034, 0.3), timber("a97a48", along="z", seed=6), 0.002, mat="satin", bottom=False)
            note = m.part()
            bill = Art(0.12, 0.07).rect(0, 0, 0.108, 0.058, "8fbf7a", 0.006).oval(0, 0, 0.02, 0.02, "d9ecc0").rect(0, 0, 0.094, 0.044, "8fbf7a", 0.004).oval(0, 0, 0.019, 0.019, "e2f0cc")
            note.box((0, 0, 0), (0.12, 0.012, 0.066), lambda s: np.where((s.m[:, 1] > 0.5)[:, None], bill.over(s.fill("5f9a58"), s.x, -s.z), shade(s.fill("cfe0b4"), 0.12 * np.sin(s.y * 2600))), 0.001, mat="matt")
            for i, x in enumerate((-0.145, 0.0, 0.145)):
                m.place(note, (x, 0.051, 0.003), spin(90 + 5 * (i - 1)), tint=("ffffff", "ffd0b0", "c8d8ff")[i])
            coin = m.part()
            coin.lathe([(0.0165, 0), (0.0165, 0.005), (0.015, 0.006), (0, 0.006)], 10, coin_paint(0.0165), mat="brass")
            rng = Random(3)
            for i in range(11):
                x = (-0.145, 0.0, 0.145)[i % 3] + rng.uniform(-0.036, 0.036)
                m.place(coin, (x, 0.051 + 0.005 * (i // 6), 0.108 + rng.uniform(-0.03, 0.03)), spin(rng.uniform(0, 360), rng.uniform(-12, 12), rng.uniform(-12, 12)), tint=("ffffff", "ffffff", "d9dfe6")[i % 3])

    with m.joint("Drawer", (0, 0.08, 0.186)):
        drawer(0.25 if state == "open" else 0.0)
    if state == "closed":
        m.clip(
            "Open",
            {
                "Keys": {"translation": [(0, 0, 0, 0), (0.08, 0, -0.008, 0), (0.18, 0, 0, 0), (0.9, 0, 0, 0)]},
                "Crank": {"rotation": [(0, 0, 0, 0), (0.12, 0, 0, 0), (0.35, 0, 70, 0), (0.6, 0, 0, 0), (0.9, 0, 0, 0)]},
                "Price": {"translation": [(0, 0, 0, 0), (0.3, 0, 0, 0), (0.38, 0, 0.022, 0), (0.48, 0, -0.004, 0), (0.56, 0, 0, 0), (0.9, 0, 0, 0)]},
                "Drawer": {"translation": [(0, 0, 0, 0), (0.42, 0, 0, 0), (0.62, 0, 0, 0.26), (0.74, 0, 0, 0.243), (0.9, 0, 0, 0.25)]},
            },
        )
    return m


@entry("cook-host-stand", "Host stand", (24, 22), "A teal lectern with a sloping oak top, an open bookings diary and a small brass lamp. Guests stand on the +Z side.", scale="life")
def host_stand():
    m = Piece((1024, 1024), ao=0.1, mat="satin", floor=True)
    teal = enamel(TEAL, seed=3)
    m.slab((0, 0, 0), (0.62, 0.07, 0.48), enamel(INK, worn=0.3), r=0.03, b=0.01, bottom=False)
    taper(m, 0.54, 0.4, 0.02, [(0, 0.065), (0.02, 0.13), (0.03, 0.86), (0.0, 0.94), (0.0, 0.965)], teal, seg=2, bottom=False)
    # Raised front panel with a brass plate and a fork and spoon.
    plate = Art(0.24, 0.24).oval(0, 0, 0.108, 0.108, "f3e3c0").oval(0, 0, 0.098, 0.098, "f8edd2")
    for x, kind in ((-0.03, "fork"), (0.034, "spoon")):
        plate.line([(x, -0.072), (x, 0.012)], TEAL, 0.012)
        if kind == "spoon":
            plate.oval(x, 0.044, 0.02, 0.031, TEAL)
        else:
            plate.line([(x - 0.018, 0.074), (x - 0.018, 0.034), (x, 0.014), (x + 0.018, 0.034), (x + 0.018, 0.074)], TEAL, 0.0085).line([(x, 0.074), (x, 0.02)], TEAL, 0.0085)
    with m.at((0, 0.5, 0.171), spin(pitch=-0.8)):
        panel(m, (0, 0, 0), (0.38, 0.6, 0.014), enamel("2a7f77", seed=5), r=0.014, b=0.007)
        puck(m, (0, 0.02, 0.012), 0.122, 0.014, brass(), n=26, mat="brass", b=0.006)
        puck(m, (0, 0.02, 0.0245), 0.108, 0.003, lambda s: plate.over(s.fill("f8edd2"), s.x, -s.z), n=26, b=0.001, density=1.3)
    # The top slopes towards the host, who stands behind.
    tilt = spin(pitch=-13)
    with m.at((0, 1.0, 0.0), tilt):
        m.slab((0, -0.022, 0), (0.68, 0.045, 0.54), timber(OAK, plank=0.135, seed=6), r=0.025, b=0.011, soft=2)
        m.slab((0, 0.022, -0.236), (0.6, 0.022, 0.026), timber("b57440", seed=7), r=0.01, b=0.006)
        book = m.part()

        def page(s):
            c = lay(s.fill("fbf3dc"), "d8c49a", 0.5 * ease(0.03, 0.0, s.x))
            row = np.abs(np.remainder((s.z + 0.12) / 0.026, 1) - 0.5)
            c = lay(c, "a7b9c6", 0.7 * ease(0.05, 0.02, 0.5 - row) * (s.x > 0.02) * (s.x < 0.19) * (np.abs(s.z) < 0.12))
            word = np.sin(np.floor((s.z + 0.12) / 0.026) * 7.7) * 0.05 + 0.1
            return lay(c, "4a4a5a", 0.65 * ease(0.2, 0.1, row) * (s.x > 0.028) * (s.x < word) * (np.abs(s.z) < 0.1) * ease(-0.2, 0.2, noise(s.p, (120, 1, 1), 3, 1)))

        x = np.linspace(0, 1, 7)
        rows = np.array([[(0.205 * q, 0.012 + 0.03 * sin(pi * q**0.7) * (1 - 0.35 * q), z) for q in x] for z in (0.14, 0, -0.14)])
        book.grid(rows, page, density=1.3)
        for k, z in ((1, 0.14), (-1, -0.14)):
            edge = np.array([[(0.205 * q, 0.003, z) for q in x], [(0.205 * q, 0.012 + 0.03 * sin(pi * q**0.7) * (1 - 0.35 * q), z) for q in x]])
            book.grid(edge if k > 0 else edge, lambda s: shade(s.fill("efe2bf"), 0.1 * np.sin(s.y * 2400)), flip=k < 0, density=0.6)
        with m.at((-0.04, 0.023, 0.02), spin(4)):
            m.slab((0, 0, 0), (0.44, 0.008, 0.31), enamel(CHERRY, seed=8), r=0.008, b=0.003)
            m.place(book)
            m.place(book, R=np.diag([-1.0, 1, 1]))
            m.tube([(0.0, 0.03, -0.14), (0.012, 0.03, -0.02), (0.016, 0.034, 0.1), (0.02, 0.01, 0.19)], 0.005, CHERRY, 5, squash=0.3, steps=2)
        m.tube([(0.22, 0.034, 0.12), (0.2, 0.034, -0.03)], [0.007, 0.0045], brass(), 8, smooth=False, mat="brass")
        # Lamp on a brass stem.
        with m.at((0.26, 0.022, -0.17)):
            m.lathe([(0.046, 0), (0.046, 0.008), (0.03, 0.018), (0.01, 0.022)], 16, brass(), mat="brass")
            m.tube([(0, 0.02, 0), (0, 0.14, 0), (-0.02, 0.2, 0.01), (-0.075, 0.2, 0.03)], 0.0068, brass(), 8, mat="brass")
            m.lathe([(0.026, 0.03), (0.034, 0.02), (0.06, -0.03), (0.062, -0.036)][::-1], 16, coat("2f8a80", 9), at=(-0.08, 0.19, 0.03), mat="gloss")
            m.lathe([(0, 0.032), (0.026, 0.031)][::-1], 16, coat("2f8a80", 9), at=(-0.08, 0.19, 0.03), mat="gloss")
            m.lathe([(0, -0.034), (0.03, -0.03), (0.05, -0.02), (0.06, -0.034)][::1], 14, lambda s: ramp(s.r / 0.06, (0, "fff8d8"), (1, "ffd98a")), at=(-0.08, 0.19, 0.03), mat="glow")
    m.socket("top", (0, 1.03, -0.02))
    return m


# Coins, stars and tips


def coin_paint(R, emblem=True):
    """Struck gold with a raised rim and a small star."""

    def paint(s):
        r = s.r / R
        flat = np.abs(s.m[:, 1]) > 0.6
        c = ramp(s.n[:, 1] * 0.5 + 0.5, (0, "d18f26"), (0.5, GOLD), (1, "ffd868"))
        c = lay(c, "c07f1e", 0.75 * flat * ease(0.1, 0.03, np.abs(r - 0.78)))
        c = lay(c, "ffe89a", 0.7 * flat * ease(0.05, 0.02, np.abs(r - 0.9)))
        if emblem:
            q = np.arctan2(s.x, -s.z)
            k = np.abs(np.remainder(q / (tau / 5) + 0.5, 1) - 0.5) * 2
            edge = R * 0.5 * (1 - 0.52 * k**0.85)
            c = lay(c, "b9761a", 0.85 * flat * ease(R * 0.06, 0, s.r - edge))
            c = lay(c, "ffe38c", 0.8 * flat * ease(0, -R * 0.07, s.r - edge))
        return lay(c, "b9761a", 0.35 * ~flat * (np.sin(s.a * 60) > 0))

    return paint


@entry("cook-coin", "Gold coin", (24, 10), "A fat gold coin standing on its edge. The Spin clip turns it once every 1.6 seconds.")
def coin():
    m = Piece(256, ao=0.02, mat="brass")
    R, t = 0.1, 0.026
    with m.joint("Coin", (0, R, 0)):
        with m.at((0, R, -t / 2), FORWARD):
            m.lathe([(0, 0.004), (0.078, 0.004), (0.082, 0), (0.094, 0), (R, 0.006), (R, t - 0.006), (0.094, t), (0.082, t), (0.078, t - 0.004), (0, t - 0.004)], 32, coin_paint(R))
    m.clip("Spin", {"Coin": {"rotation": [(0.2 * i, 45 * i, 0, 0) for i in range(9)]}})
    return m


@entry("cook-coin-stack", "Coin stack", (24, 26), "Three leaning stacks of gold coins with a few spare.")
def coin_stack():
    m = Piece(256, ao=0.03, mat="brass")
    R, t = 0.062, 0.017
    p = m.part()
    p.lathe([(R - 0.004, 0), (R, 0.004), (R, t - 0.004), (R - 0.004, t), (0.049, t), (0.046, t - 0.0025), (0, t - 0.0025)], 17, coin_paint(R))
    rng = Random(5)
    for x, z, n in ((-0.07, -0.02, 7), (0.062, -0.045, 4), (0.012, 0.075, 2)):
        for i in range(n):
            m.place(p, (x + rng.uniform(-0.006, 0.006) + 0.001 * i, t * i, z + rng.uniform(-0.006, 0.006)), spin(rng.uniform(0, 360)), tint=np.full(3, 255 * (0.86 + 0.14 * (i + 1) / n)))
    m.place(p, (0.14, 0.001, 0.05), spin(20))
    with m.resting():
        m.place(p, (-0.118, 0.028, 0.072), spin(-30) @ spin(pitch=52))
    return m


@entry("cook-gold-star", "Gold star", (18, 8), "A plump gold star for ratings and rewards, 0.3 m across. The Pop clip lands it with a bounce.")
def gold_star():
    m = Piece(256, ao=0.03, mat="gloss")
    r = 0.155
    o = star(r, 0.56)
    # Round each point a little.
    o = np.array([q for i, p in enumerate(o) for q in ((p,) if i % 2 else (p * 0.95 + 0.05 * o[i - 1] * 1.0, p * 0.95 + 0.05 * o[(i + 1) % 10]))])

    def gold(s):
        k = np.abs(np.remainder(np.arctan2(s.x, -s.z) / (tau / 5) + 0.5, 1) - 0.5) * 2
        c = lay(s.fill("f6b932"), "ffe07a", 0.8 * ease(0.75, 0.0, k) * ease(0.0, 0.05, s.r))
        c = lay(c, "e2951f", 0.55 * ease(0.6, 1.0, k))
        return lay(c, "fff2b8", 0.8 * ease(0.016, 0.008, np.hypot(s.x + 0.035, (-s.z - 0.052) * 0.7) - 0.004) * (s.m[:, 1] > 0.3))

    with m.joint("Star", (0, 0.15, 0)):
        with m.at((0, 0.15, 0), FORWARD):
            for sign in (1, -1):
                rows = [np.column_stack((o[:, 0] * k, np.full(len(o), sign * y), -o[:, 1] * k)) for k, y in ((1, 0.0), (0.985, 0.014), (0.9, 0.026), (0.55, 0.043), (0.22, 0.054), (0.0, 0.057))]
                P = np.array(rows)
                P = np.concatenate((P, P[:, :1]), 1)
                m.grid(P[:, ::-1] if sign < 0 else P, gold, planar=True, crease=38, flip=True)
    m.clip("Pop", {"Star": {"scale": [(0, 0.05, 0.05, 0.05), (0.18, 1.28, 1.28, 1.28), (0.3, 0.9, 0.9, 0.9), (0.42, 1.06, 1.06, 1.06), (0.54, 1, 1, 1), (1, 1, 1, 1)], "rotation": [(0, -200, 0, 0), (0.3, 12, 0, 0), (0.45, -5, 0, 0), (0.6, 0, 0, 0), (1, 0, 0, 0)]}})
    return m


@entry("cook-tip-jar", "Tip jar", (20, 18), "A glass jar of coins and rolled notes, with a card tied round its neck.")
def tip_jar():
    m = Piece(512, ao=0.04, mat="satin")
    p = m.part()
    p.lathe([(0.026, 0), (0.028, 0.003), (0.026, 0.0075), (0, 0.0075)], 11, coin_paint(0.028), mat="brass")
    p.lathe([(0, 0), (0.026, 0)], 11, GOLD, mat="brass", density=0.4)
    m.lathe([(0.072, 0.008), (0.074, 0.06), (0.05, 0.082), (0, 0.086)], 14, lambda s: shade(s.fill("c98c28"), 0.18 * np.sin(s.y * 900) + 0.12 * noise(s.p, 40, 1)), mat="brass", density=0.6)
    rng = Random(8)
    for i in range(20):
        a = i * 2.39996
        r = 0.055 * (i / 20) ** 0.5
        m.place(p, (r * sin(a), 0.086 - 0.35 * r + 0.005 * (i % 2), r * cos(a)), spin(rng.uniform(0, 360), rng.uniform(-24, 24), rng.uniform(-24, 24)))
    for i in range(9):
        a = i * tau / 9
        m.place(p, (0.069 * sin(a), 0.03 + 0.024 * (i % 2), 0.069 * cos(a)), spin(np.degrees(a), 78, 20 * i))
    for a, lean, tone in ((0.6, 14, "9cc987"), (3.4, 18, "e7b49a")):
        roll = lambda s, tone=tone: lay(shade(s.fill(tone), 0.08 * np.sin(s.a * 9)), "fffdf0", 0.6 * ease(0.055, 0.062, np.abs(s.y - 0.07)))  # noqa: E731
        m.lathe([(0.017, 0), (0.017, 0.14), (0.012, 0.14), (0.012, 0.09)], 12, roll, at=(0.022 * sin(a), 0.07, 0.022 * cos(a)), R=spin(np.degrees(a), lean), mat="matt")

    def glass(s):
        return lay(s.fill("d9eeec"), "ffffff", ease(0.14, 0.05, np.abs(s.a + 0.7)) + 0.6 * ease(0.07, 0.03, np.abs(s.a + 0.42)))

    m.lathe([(0, 0.001), (0.078, 0.001), (0.086, 0.01), (0.088, 0.11), (0.08, 0.142), (0.066, 0.156), (0.066, 0.17)], 26, glass, mat="glass")
    m.lathe([(0.066, 0.166), (0.072, 0.169), (0.073, 0.178), (0.068, 0.182), (0.062, 0.178)], 26, lambda s: s.fill("e8f4f0"), mat="gloss", density=0.6)
    twine = np.linspace(0, tau, 19)[:-1]
    m.tube([(0.0705 * sin(a), 0.158, 0.0705 * cos(a)) for a in twine], 0.0042, "c2955a", 5, closed=True, density=0.7)
    card = Art(0.11, 0.07, 2200).text("TIPS", 0, 0.002, 0.027, CHERRY, bold=1.9, space=3.2)
    with m.at((0.006, 0.098, 0.0945), spin(0, -4, -5)):
        m.box((0, -0.034, 0), (0.108, 0.068, 0.004), lambda s: np.where((s.m[:, 2] > 0.5)[:, None], card.over(shade(s.fill("fbf0d2"), 0.03 * noise(s.p, 30, 1)), s.x, s.y - 0.034), s.fill("e6d3a4")), 0.001, density=1.6, mat="matt")
    m.tube([(-0.02, 0.158, 0.07), (-0.012, 0.142, 0.09), (0.0, 0.126, 0.097)], 0.0028, "c2955a", 5, steps=2)
    return m


# Signs and clocks


@entry("cook-menu-board", "Menu board", (22, 14), scale="life", burger="An oak A-board with a burger chalked on both sides.", pizza="The same board with a slice of pizza.", noodles="The same board with a steaming bowl of noodles.", fish="The same board with a fish.")
def menu_board(state):
    m = Piece((1024, 512), ao=0.08, mat="satin", floor=True)
    w, h = 0.6, 0.98
    art = Art(0.5, 0.78, 1100)
    art.text("TODAY", 0, 0.31, 0.062, "f4c95c", bold=1.7, space=3.4)
    art.line([(-0.19, 0.25), (-0.06, 0.244), (0.06, 0.256), (0.19, 0.25)], CHALK, 0.006)
    ICONS[state](art, 0, 0.05, 0.135, CHALK)
    for i in range(3):
        y = -0.18 - 0.055 * i
        art.line([(-0.18, y), (-0.18 + (0.2, 0.15, 0.18)[i], y + 0.004)], CHALK, 0.007).line([(0.1, y), (0.18, y)], "f4c95c", 0.007)
    for x in (-0.2, 0.2):
        art.poly([(x + u, v - 0.345) for u, v in star(0.022, 0.42)], "e98a7a")

    def slate(s):
        c = shade(s.fill(SLATE), 0.06 * noise(s.p, 5, 1))
        c = lay(c, "71807c", 0.2 * ease(0.1, 0.8, noise(s.p, (3, 7, 14), 4)))
        return art.over(c, s.x, -s.z, 0.9 + 0.1 * noise(s.p, 60, 2))

    oak = timber(OAK, along="y", seed=3)
    rail = timber(OAK, along="x", seed=4)
    leaf_ = m.part()
    for x in (-1, 1):
        leaf_.box((x * (w / 2 - 0.03), 0, 0), (0.06, h, 0.034), oak, 0.008, density=0.9)
    for y, t in ((0.07, 0.055), (h - 0.062, 0.062)):
        leaf_.box((0, y, 0), (w - 0.11, t, 0.03), rail, 0.006, density=0.9)
    panel(leaf_, (0, (0.125 + h - 0.062) / 2, -0.004), (w - 0.1, h - 0.062 - 0.115, 0.012), slate, r=0.004, b=0.001, seg=1, density=1.5, mat="matt")
    leaf_.box((0, 0.12, -0.012), (w - 0.1, h - 0.18, 0.008), timber("a9713c", seed=5), 0.001, density=0.5)
    lean = 13.5
    z = h * sin(np.radians(lean))
    m.place(leaf_, (0, 0, z + 0.004), spin(pitch=-lean))
    m.place(leaf_, (0, 0, -z - 0.004), spin(180) @ spin(pitch=-lean))
    top_ = h * cos(np.radians(lean))
    for x in (-0.2, 0.2):
        m.tube([(x - 0.03, top_ - 0.012, 0), (x + 0.03, top_ - 0.012, 0)], 0.013, brass(), 9, mat="brass", smooth=False)
    m.tube([(0.262, 0.32, 0.17), (0.262, 0.285, 0.06), (0.262, 0.285, -0.06), (0.262, 0.32, -0.17)], 0.005, brass(), 6, mat="brass", steps=2, density=0.7)
    return m


@entry("cook-open-sign", "Open sign", (12, 6), open="A teal OPEN sign on a cord. It hangs from the pivot and the Swing clip rocks it.", closed="The cherry side, reading CLOSED.")
def open_sign(state):
    on = state == "open"
    m = Piece((1024, 512), ao=0.04, mat="gloss")
    tone, lit = ("2f8a80", "57ad9e") if on else (CHERRY, "d6605c")
    w, h, y = 0.5, 0.21, -0.235
    art = Art(w, h, 1500)
    art.rect(0, 0, w - 0.035, h - 0.035, "f3dfae", 0.055).rect(0, 0, w - 0.05, h - 0.05, tone, 0.048)
    art.text("OPEN" if on else "CLOSED", 0, 0.0, 0.084 if on else 0.068, "fff3d2", bold=1.9, space=3.6)
    for x in (-1, 1):
        if on:
            art.poly([(x * 0.202 + u, v) for u, v in star(0.017, 0.42)], "f3dfae")
    with m.joint("Sign"):
        with m.at((0, y, 0)):
            panel(m, (0, 0, -0.013), (w, h, 0.026), coat(tone, 3, lit=lit), r=0.07, b=0.008, seg=6, soft=2, art=art, density=1.4)
            back = Art(w, h, 700).rect(0, 0, w - 0.05, h - 0.05, tint(tone, -0.18), 0.05)
            m.grid(np.array([[(q[0] * 0.97, -q[1] * 0.97 * k, -0.0129) for q in rounded(w, h, 0.07, 6)[::-1]] for k in (1.0,)] + [[(0, 0, -0.0129)] * 28]), lambda s: back.over(s.fill(tone), s.x, s.y), planar=False, density=0.35, flip=True)
        for x in (-1, 1):
            puck(m, (x * 0.17, y + 0.078, 0.013), 0.0125, 0.007, brass(), n=11, mat="brass")
            m.tube([(x * 0.17, y + 0.08, 0.006), (x * 0.085, y * 0.38, 0.003), (0, -0.004, 0)], 0.0052, "d9c08a", 6, steps=2)
        m.lathe([(0, -0.012), (0.011, -0.008), (0.014, 0), (0.011, 0.008), (0, 0.012)], 11, brass(), mat="brass")
    m.clip("Swing", {"Sign": {"rotation": [(0.2 * i, 0, 0, 5.5 * sin(tau * i / 16)) for i in range(17)]}})
    return m


@entry("cook-wall-clock", "Kitchen clock", (16, 6), "A round cherry clock with chunky numerals. The back is at Z = 0. The Run clip sweeps the hands through twelve hours in 24 seconds.")
def wall_clock():
    m = Piece(512, ao=0.04, mat="gloss")
    R = 0.23
    face = Art(0.42, 0.42, 1300).oval(0, 0, 0.2, 0.2, "fbf3dd")
    for i in range(60):
        a, k = i * tau / 60, i % 5 == 0
        r0 = 0.166 if k else 0.177
        if i % 15:
            face.line([(r0 * sin(a), r0 * cos(a)), (0.185 * sin(a), 0.185 * cos(a))], INK if k else "b9a88a", 0.0085 if k else 0.004)
    for t, x, y in (("12", 0, 0.158), ("3", 0.158, 0), ("6", 0, -0.158), ("9", -0.158, 0)):
        face.text(t, x, y, 0.044, INK, bold=2.0, space=3)
    face.line([(-0.024, 0.062), (-0.024, 0.046), (-0.02, 0.04)], TEAL, 0.004).poly([(-0.03, 0.052), (0.03, 0.052), (0.022, 0.03), (-0.022, 0.03)], TEAL).line([(0.03, 0.047), (0.054, 0.05)], TEAL, 0.006)
    m.lathe([(R - 0.01, 0), (R, 0.008), (R, 0.036), (R - 0.012, 0.05), (R - 0.028, 0.05), (R - 0.036, 0.034)], 36, coat(CHERRY, 4), R=FORWARD)
    m.lathe([(R - 0.034, 0.032), (0, 0.032)], 36, lambda s: face.over(s.fill("fbf3dd"), s.x, -s.z), R=FORWARD, density=1.6)

    def hand(name, long, wide, z, tail, start):
        with m.joint(name, (0, 0, z)):
            o = np.array([(-wide * 0.5, tail), (wide * 0.5, tail), (wide * 0.5, -long * 0.62), (wide * 0.95, -long * 0.7), (0, -long), (-wide * 0.95, -long * 0.7), (-wide * 0.5, -long * 0.62)])
            with m.at((0, 0, z), spin(roll=start) @ FORWARD):
                m.prism(o, [(0, 0), (0, 0.004), (0.0015, 0.006)], INK, bottom=False)

    # Starts at ten past ten.
    hand("Hour hand", 0.098, 0.017, 0.036, 0.02, -305)
    hand("Minute hand", 0.145, 0.0125, 0.043, 0.026, -60)
    puck(m, (0, 0, 0.044), 0.0155, 0.012, brass(), n=14, mat="brass")
    n = 48
    m.clip("Run", {"Hour hand": {"rotation": [(24 * i / n, 0, 0, -360 * i / n) for i in range(n + 1)]}, "Minute hand": {"rotation": [(24 * i / n, 0, 0, -90 * i) for i in range(n + 1)]}})
    return m


@entry("cook-egg-timer", "Egg timer", (20, 18), "A cream egg timer on a teal foot. The Tick clip turns the top one step at a time and ends in a shake.")
def egg_timer():
    m = Piece(512, ao=0.03, mat="gloss")
    H, R = 0.205, 0.081
    prof = lambda t: (R * sin(t) * (1 + 0.13 * cos(t)), 0.02 + H * (1 - cos(t)) / 2)  # noqa: E731
    split = 0.52

    def egg(s):
        return shade(lay(s.fill("f7ecd2"), "fffaf0", 0.6 * ease(0, 1, s.n[:, 1])), 0.02 * noise(s.p, 14, 1))

    def dial(s):
        c = egg(s)
        q = s.a / (tau / 12)
        near = np.abs(q - np.round(q)) * tau / 12 * np.maximum(s.r, 1e-3)
        long = np.where(np.round(q) % 3 == 0, 0.026, 0.015)
        mark = ease(0.0035, 0.002, near) * (s.y > 0.126) * (s.y < 0.126 + long)
        return lay(c, CHERRY, mark)

    with m.joint("Egg", (0, 0.02, 0)):
        t = np.linspace(0.35, pi * split, 8)
        m.lathe([prof(q) for q in t], 26, coat("2f8a80", 5))
        m.lathe([(0.08, 0.1185), (0.0855, 0.1195), (0.0855, 0.1245), (0.08, 0.1255)], 26, chrome(), mat="steel")
        mark = Art(0.03, 0.03).poly([(-0.009, -0.009), (0.009, -0.009), (0, 0.009)], "fff3d2")
        panel(m, (0, 0.104, 0.0775), (0.022, 0.022, 0.004), coat("2f8a80", 5), r=0.004, b=0.001, art=mark, seg=1, density=1.8)
        with m.joint("Top", (0, 0.125, 0)):
            t = np.linspace(pi * split, pi, 9)
            m.lathe([(max(0, prof(q)[0]), prof(q)[1]) for q in t], 26, dial, density=1.4)
    m.lathe([(0, 0), (0.058, 0), (0.066, 0.008), (0.06, 0.02), (0.044, 0.034), (0.036, 0.036)], 24, coat("2f8a80", 6))
    n = 12
    steps = [(0.0, 0.0)]
    for i in range(n):
        steps += [(0.25 * i + 0.17, -30 * i), (0.25 * i + 0.25, -30 * (i + 1))]
    steps += [(3.8, -360)]
    m.clip("Tick", {"Top": {"rotation": [(t, a, 0, 0) for t, a in steps]}, "Egg": {"rotation": [(0, 0, 0, 0), (3.0, 0, 0, 0), *[(3.0 + 0.05 * i, 0, 0, 7 * (-1) ** i * (1 - i / 13)) for i in range(1, 13)], (3.7, 0, 0, 0), (3.8, 0, 0, 0)]}})
    return m


@entry("cook-blueprint", "Equipment blueprint", (24, 34), rolled="A blue plan rolled up and tied with cord, ready to carry.", open="Unrolled to show a cooker drawn in white line.")
def blueprint(state):
    m = Piece((1024, 512) if state == "open" else 512, ao=0.05, mat="matt")
    BLUE_, LINE = "2f6f9e", "e6f3f8"

    def grid_(s, x, z):
        c = shade(s.fill(BLUE_), 0.05 * noise(s.p, 6, 1))
        for k, a in ((0.02, 0.16), (0.1, 0.28)):
            d = np.minimum(np.abs(x / k - np.round(x / k)), np.abs(z / k - np.round(z / k))) * k
            c = lay(c, "a9d3e6", a * ease(0.0016, 0.0006, d))
        return c

    if state == "rolled":
        L, R = 0.46, 0.05
        with m.resting():
            with m.at((0, R, 0), ON_SIDE):
                out = lambda s: lay(grid_(s, s.a * R, s.y), "e6f3f8", 0.9 * ease(0.222, 0.225, np.abs(s.y)))  # noqa: E731
                m.lathe([(R, -L / 2), (R, L / 2)], 22, out)
                for k in (-1, 1):
                    ends = lambda s: lay(s.fill("d7e8ef"), BLUE_, ease(0.1, 0.35, np.sin((s.r - s.a / tau * 0.0125) / 0.0125 * tau)) * (s.r > 0.012))  # noqa: E731
                    m.lathe([(R, 0), (0.012, -0.004), (0, -0.012)], 22, ends, at=(0, k * L / 2, 0), R=np.eye(3) if k > 0 else spin(pitch=180))
                # The loose edge of the sheet.
                m.lathe([(R + 0.003, -L / 2), (R + 0.003, L / 2)], 5, out, arc=(0.5, 1.4), density=0.8)
            a = np.linspace(0, tau, 21)[:-1]
            for x in (-0.012, 0.012):
                m.tube([(x + 0.004 * sin(q), R + (R + 0.006) * cos(q), (R + 0.006) * sin(q)) for q in a], 0.0055, CHERRY, 6, closed=True)
            for k in (-1, 1):
                m.tube([(0, 2 * R + 0.006, 0.01), (0.03 * k, 2 * R + 0.032, 0.02 + 0.01 * k), (0.056 * k, 2 * R + 0.022, 0.014), (0.036 * k, 2 * R + 0.004, 0.012), (0, 2 * R + 0.006, 0.01)], 0.0048, CHERRY, 6)
                m.tube([(0, 2 * R + 0.006, 0.01), (0.03 * k, 2 * R - 0.004, 0.036), (0.045 * k, R + 0.022, 0.056)], [0.0048, 0.0048, 0.006], CHERRY, 6)
        return m
    w, d, r = 0.56, 0.42, 0.024
    art = Art(w, d, 1500)
    ink_ = LINE
    art.line([(-0.25, -0.18), (0.25, -0.18), (0.25, 0.18), (-0.25, 0.18), (-0.25, -0.18)], ink_, 0.004)
    # Front view of a cooker, with dimensions and a title block.
    x, y = -0.07, -0.02
    art.line([(x - 0.11, y - 0.1), (x + 0.11, y - 0.1), (x + 0.11, y + 0.1), (x - 0.11, y + 0.1), (x - 0.11, y - 0.1)], ink_, 0.0055)
    art.line([(x - 0.11, y + 0.055), (x + 0.11, y + 0.055)], ink_, 0.004)
    art.line([(x - 0.075, y - 0.07), (x + 0.075, y - 0.07), (x + 0.075, y + 0.02), (x - 0.075, y + 0.02), (x - 0.075, y - 0.07)], ink_, 0.004).line([(x - 0.06, y + 0.036), (x + 0.06, y + 0.036)], ink_, 0.0055)
    for k in range(4):
        q = [(x - 0.075 + 0.05 * k + 0.0125 * cos(t), y + 0.078 + 0.0125 * sin(t)) for t in np.linspace(0, tau, 14)]
        art.line(q, ink_, 0.004)
    for k in (-1, 1):
        art.line([(x + 0.055 * k - 0.032, y + 0.112), (x + 0.055 * k + 0.032, y + 0.112)], ink_, 0.0055)
    art.line([(x - 0.11, y - 0.132), (x + 0.11, y - 0.132)], ink_, 0.003)
    for k in (-1, 1):
        art.line([(x + 0.11 * k, y - 0.122), (x + 0.11 * k, y - 0.142)], ink_, 0.003).line([(x + 0.1 * k, y - 0.127), (x + 0.11 * k, y - 0.132), (x + 0.1 * k, y - 0.137)], ink_, 0.003)
    art.rect(0.178, 0.106, 0.112, 0.112, ink_, 0.006).rect(0.178, 0.106, 0.102, 0.102, BLUE_, 0.003).poly([(0.178 + u, 0.106 + v) for u, v in star(0.034, 0.45)], "f7d06a")
    for i in range(4):
        art.line([(0.125, 0.018 - 0.028 * i), (0.125 + (0.1, 0.07, 0.09, 0.05)[i], 0.018 - 0.028 * i)], ink_, 0.004)
    # A sheet with curled ends, weighed down at the left by its own roll.
    curl = lambda q: (w / 2 + (r + 0.004 * q) * sin(q), r + 0.003 - (r + 0.003 * q) * cos(q))  # noqa: E731
    right = [curl(q) for q in np.linspace(0, 1.5 * pi, 10)]
    line = [(-x, y) for x, y in right[::-1]] + [(x, 0.0025) for x in np.linspace(-w / 2, w / 2, 7)[1:-1]] + right
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(line), axis=0).T))]
    run -= run[-1] / 2
    rows = np.array([[(x, y, z) for x, y in line] for z in (d / 2, -d / 2)])
    flat_ = lambda s: art.over(grid_(s, s.x, s.z), s.x, -s.z)  # noqa: E731
    m.grid(rows, lambda s: np.where((np.abs(s.x) < w / 2 - 0.001)[:, None] & (s.y < 0.01)[:, None], flat_(s), grid_(s, s.x + s.y, s.z)), density=1.2)
    m.grid(rows, lambda s: shade(s.fill("cfe2ea"), 0.03 * noise(s.p, 9, 2)), flip=True, density=0.5)
    m.socket("top", (0, 0.004, 0))
    return m


@entry("cook-queue-rope", "Queue rope", (22, 14), "Two brass posts and a cherry rope. The posts stand 1 m apart, so the next length can share one.", scale="life")
def queue_rope():
    m = Piece(512, ao=0.07, mat="brass")
    post = m.part()
    post.lathe(
        [(0.16, 0), (0.165, 0.012), (0.155, 0.026), (0.11, 0.038), (0.05, 0.05), (0.03, 0.07), (0.024, 0.1), (0.024, 0.78), (0.036, 0.792), (0.036, 0.812), (0.024, 0.824), (0.03, 0.85), (0.05, 0.868), (0.055, 0.895), (0.045, 0.925), (0.024, 0.942), (0, 0.946)],
        20,
        lambda s: lay(brass()(s), "fff2bd", 0.55 * ease(0.32, 0.05, np.abs(s.a + 0.65)) * ease(0.6, 0.2, np.abs(s.n[:, 1]))),
    )
    for k in (-1, 1):
        m.place(post, (k * 0.5, 0, 0))
    x = np.linspace(-1, 1, 17)
    path = [(0.455 * q, 0.79 - 0.24 * (1 - np.cosh(1.5 * q) / np.cosh(1.5)) / (1 - 1 / np.cosh(1.5)), 0) for q in x]

    def velvet(s):
        twist = np.sin(2 * (np.arctan2(s.p[:, 2], s.p[:, 1] - np.interp(s.p[:, 0], [q[0] for q in path], [q[1] for q in path]))) + s.p[:, 0] * 95)
        return shade(lay(s.fill("a82631"), "7a1822", 0.7 * ease(0.2, -0.8, twist)), 0.05 * noise(s.p, 50, 1))

    m.tube(path, 0.021, velvet, 10, smooth=False, ends=(False, False), mat="satin", density=1.3)
    for k in (-1, 1):
        a = V(*path[0 if k < 0 else -1])
        b = V(*path[1 if k < 0 else -2])
        d = unit(b - a)
        m.tube([a - d * 0.012, a + d * 0.05], 0.026, brass(), 11, smooth=False)
        m.tube([a - d * 0.012, a - d * 0.02 + V(0, 0.012, 0), V(k * 0.476, 0.802, 0)], 0.0085, brass(), 7, steps=2)
    return m


# Safety and cleaning


@entry("cook-fire-extinguisher", "Fire extinguisher", (26, 14), ready="A stout red extinguisher with a brass valve. The nozzle socket is the end of the hose.", spraying="Foam bursts from the raised hose in a one second loop, towards +Z.")
def fire_extinguisher(state):
    on = state == "spraying"
    m = Piece(512, ao=0.05, mat="gloss")
    red = coat("c42b2c", 3)
    label = Art(0.17, 0.17, 1500).rect(0, 0, 0.15, 0.15, "fbf1d8", 0.018)
    flame_ = [(0, 0.056), (0.02, 0.03), (0.028, 0.004), (0.022, -0.022), (0, -0.034), (-0.022, -0.022), (-0.029, 0.002), (-0.016, 0.02), (-0.008, 0.012)]
    label.poly([(x, y + 0.004) for x, y in flame_], "f08a2a").poly([(x * 0.5, y * 0.5 - 0.012) for x, y in flame_], "ffd35c")
    label.line([(0.05 * cos(t), 0.05 * sin(t) + 0.004) for t in np.linspace(0, tau, 26)], "c42b2c", 0.009).line([(-0.035, 0.039), (0.035, -0.031)], "c42b2c", 0.009)

    def body(s):
        c = red(s)
        front = np.abs(s.a) < 0.8
        return np.where(front[:, None], label.over(c, s.a * 0.115, s.y - 0.2), c)

    m.lathe(curve([(0.098, 0.004), (0.114, 0.02), (0.117, 0.1), (0.117, 0.28), (0.108, 0.34), (0.074, 0.386), (0.036, 0.402)], 2), 28, body, density=1.25)
    m.lathe([(0, 0), (0.104, 0), (0.121, 0.008), (0.121, 0.028), (0.116, 0.034)], 28, ink())
    m.lathe([(0.034, 0.398), (0.036, 0.41), (0.034, 0.44), (0.024, 0.45), (0, 0.452)], 14, brass(), mat="brass")
    m.box((0, 0.446, -0.02), (0.042, 0.03, 0.07), brass(), 0.008, mat="brass")
    # Carrying handle below, squeeze lever above.
    m.beam((0, 0.462, -0.03), (0, 0.472, 0.115), 0.034, 0.012, ink(), 0.004)
    m.beam((0, 0.476, -0.04), (0, 0.49 if on else 0.514, 0.105), 0.034, 0.012, red, 0.004)
    gauge(m, (0, 0.424, 0.03), 0.02, 0)
    ring = np.linspace(0, tau, 11)[:-1]
    m.tube([(0.03 + 0.016 * sin(q), 0.484 + 0.016 * cos(q), -0.03) for q in ring], 0.0032, "f3c35a", 5, closed=True, mat="brass")
    if on:
        hose = [(0.02, 0.44, -0.01), (0.09, 0.43, -0.02), (0.165, 0.34, 0.0), (0.18, 0.28, 0.07), (0.15, 0.3, 0.16)]
        tip, d = V(*hose[-1]), unit(V(-0.12, 0.1, 1))
    else:
        hose = [(0.02, 0.44, -0.01), (0.09, 0.44, -0.01), (0.15, 0.36, 0.0), (0.145, 0.22, 0.01), (0.138, 0.14, 0.012)]
        tip, d = V(*hose[-1]), V(0.02, -1, 0.02)
    m.tube(hose, 0.0125, ink("33323c"), 9, steps=4, ends=(False, False))
    d = unit(d)
    side = unit(V(1, 0, 0) - d * d[0])
    R = np.column_stack((side, d, np.cross(side, d)))
    m.lathe([(0.016, -0.012), (0.019, 0.0), (0.017, 0.02), (0.021, 0.055), (0.031, 0.08), (0.027, 0.08), (0.016, 0.05)], 14, ink(), at=tip, R=R)
    m.lathe([(0.02, -0.004), (0.022, 0.0), (0.02, 0.012)], 14, brass(), at=tip, R=R, mat="brass")
    if not on:
        m.tube([(0.118, 0.17, 0.012), (0.152, 0.168, 0.012)], 0.008, brass(), 7, mat="brass", smooth=False)
    end = tip + d * 0.08
    m.socket("nozzle", end)
    if on:
        rng = Random(2)
        off = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(13)]

        def path(t, i):
            return d * 0.52 * t + (side * off[i][0] + np.cross(side, d) * off[i][1]) * 0.1 * t**1.3 - V(0, 1, 0) * 0.05 * t * t

        m.clip("Spray", puffs(m, "Foam", 9, 1.0, end, path, lambda t, i: (0.35 + 1.5 * t**0.8) * ease(1.0, 0.72, t) * ease(0, 0.06, t), lambda m, i: puff_ball(m, i, 0.041, "bfd3e0", "ffffff", 7, "matt", lobes=1), n=8))
    return m


@entry("cook-mop-bucket", "Mop and bucket", (26, 16), "A yellow bucket on castors with a cherry wringer, soapy water and a string mop.", scale="life")
def mop_bucket():
    m = Piece((1024, 512), ao=0.09, mat="satin", floor=True)
    yellow = coat("eeb52f", 2, lit="ffdc7c")
    for x in (-0.17, 0.17):
        for z in (-0.105, 0.105):
            m.lathe([(0, -0.012), (0.026, -0.012), (0.03, -0.008), (0.03, 0.008), (0.026, 0.012), (0, 0.012)], 12, "33323a", at=(x, 0.03, z), R=ON_SIDE)
            m.box((x, 0.034, z), (0.034, 0.034, 0.03), chrome(), 0.006, mat="steel")
    out = [(0.06, 0.066), (0.045, 0.078), (0.04, 0.1), (0.0, 0.34), (-0.012, 0.35), (-0.012, 0.366), (0.0, 0.372), (0.012, 0.366), (0.018, 0.34), (0.034, 0.2)]
    outline = [(rounded(0.52 - 2 * i, 0.36 - 2 * i, 0.09, 5), y) for i, y in out]

    drop = Art(0.16, 0.16).poly([(0, 0.062), (0.03, 0.014), (0.036, -0.014), (0.026, -0.038), (0, -0.05), (-0.026, -0.038), (-0.036, -0.014), (-0.03, 0.014)], "2f8a80").oval(-0.013, -0.018, 0.009, 0.013, "bfe3dc")

    def body(s):
        c = yellow(s)
        c = np.where((s.n[:, 2] > 0.7)[:, None], drop.over(c, s.x + 0.1, s.y - 0.21), c)
        return lay(c, "c98a1c", 0.5 * ease(0.004, 0.0015, np.abs(s.y - 0.3)) + 0.3 * ease(0.14, 0.07, s.y))

    m.prism(outline[0][0], outline, body, top=False, density=1.3)

    def suds(s):
        c = lay(s.fill("8fc7cc"), "5a9fa8", 0.6 * ease(0.2, -0.6, noise(s.p, 6, 1)))
        rim = np.maximum(np.abs(s.x) / 0.23, np.abs(s.z) / 0.15)
        foam = noise(s.p, 11, 4) + 0.7 * ease(0.75, 1.0, rim)
        c = lay(c, "f4fbf8", ease(0.15, 0.5, foam))
        return shade(c, 0.05 * np.sin(noise(s.p, 30, 2) * 9) * (foam > 0.2))

    m.flat(rounded(0.46, 0.3, 0.075, 5), 0.27, suds, mat="gloss")
    b = m.part()
    b.lathe([(0.02, 0), (0.0185, 0.012), (0.01, 0.02), (0, 0.022)], 9, lambda s: lay(s.fill("eef7f5"), "ffffff", ease(0.1, 0.8, s.n[:, 1])), mat="gloss")
    rng = Random(4)
    for i in range(9):
        m.place(b, (rng.uniform(-0.18, 0.03), 0.267, rng.uniform(-0.11, 0.11)), None, rng.uniform(0.6, 1.5))
    # Wringer hooked over the +X end.
    red = coat(CHERRY, 6)
    for z in (-0.12, 0.12):
        m.box((0.16, 0.352, z), (0.19, 0.12, 0.022), red, 0.008)
    m.box((0.247, 0.33, 0), (0.024, 0.15, 0.25), red, 0.008)
    for x, y in ((0.1, 0.425), (0.16, 0.41)):
        m.tube([(x, y, -0.115), (x, y, 0.115)], 0.024, lambda s: shade(s.fill("f3ead2"), 0.1 * np.sin(s.v * 60)), 10, smooth=False)
    m.tube([(0.2, 0.44, 0.135), (0.24, 0.54, 0.15), (0.3, 0.64, 0.15)], 0.0105, chrome(), 8, mat="steel", steps=3)
    m.tube([(0.285, 0.615, 0.15), (0.325, 0.68, 0.15)], 0.018, ink(), 9, smooth=False)
    # The mop stands in the water and leans back.
    a, e = V(-0.1, 0.275, -0.02), V(-0.21, 1.2, -0.11)
    d = unit(e - a)
    m.tube([a + d * 0.12, a + d * 0.55, e], 0.0145, timber("c98a4a", along="y", seed=5, worn=0.1), 9, steps=1)
    m.tube([e - d * 0.01, e + d * 0.04], 0.019, "2f8a80", 10, smooth=False)
    m.tube([a + d * 0.07, a + d * 0.17], [0.036, 0.021], coat("2f8a80", 7), 11, smooth=False)
    side = unit(np.cross(d, V(0, 0, 1)))
    fwd = np.cross(side, d)
    strand = lambda s: shade(lay(s.fill("f1e6cc"), "bfae8c", 0.6 * ease(0.5, 1, s.v)), 0.12 * np.sin(s.v * 60 + s.u * tau))  # noqa: E731
    for i in range(14):
        q = i * tau / 14
        w = side * cos(q) + fwd * sin(q)
        k = 1 + 0.2 * (i % 3)
        m.tube([a + d * 0.1 + w * 0.02, a + d * 0.05 + w * 0.055 * k, a - d * 0.01 + w * 0.085 * k], [0.013, 0.016, 0.015], strand, 6, steps=2, density=0.7)
    return m


@entry("cook-broom", "Kitchen broom", (22, 12), "A stiff-bristled broom with an oak handle and a teal head, standing on its bristles.", scale="life")
def broom():
    m = Piece(512, ao=0.05, mat="satin")
    m.prism(rounded(0.36, 0.075, 0.03, 3), [(0.004, 0.12), (0, 0.126), (0, 0.155), (0.012, 0.172)], coat("2f8a80", 3), mat="gloss")

    def bristle(s):
        k = np.sin(s.x * 520 + 1.5 * noise(s.p, (40, 5, 40), 1)) * np.sin(s.z * 480 + 1)
        c = lay(s.fill("d8b06a"), "8a6230", 0.65 * ease(0.1, -0.7, k))
        return lay(lay(c, "f1d79c", 0.4 * ease(0.3, 0.9, k)), "7a5a34", 0.45 * ease(0.03, 0.0, s.y))

    m.prism(rounded(0.4, 0.105, 0.03, 3), [(rounded(0.4, 0.105, 0.03, 3), 0.0), (rounded(0.385, 0.09, 0.028, 3), 0.05), (rounded(0.345, 0.062, 0.024, 3), 0.124)], bristle, top=False, mat="matt", density=1.2)
    a, b = V(0, 0.16, 0), V(0, 1.22, 0)
    m.tube([a, V(0, 0.24, 0)], [0.03, 0.019], coat("2f8a80", 4), 12, smooth=False, mat="gloss")
    m.tube([V(0, 0.2, 0), V(0, 0.7, 0), b], 0.0155, timber("c98a4a", along="y", seed=2, worn=0.1), 10, steps=1)
    m.tube([b - V(0, 0.09, 0), b + V(0, 0.012, 0)], 0.0185, coat(CHERRY, 5), 10, smooth=False, mat="gloss")
    ring = np.linspace(0, tau, 13)[:-1]
    m.tube([(0.02 * sin(q), 1.25 + 0.022 * cos(q), 0) for q in ring], 0.0038, "d9c08a", 5, closed=True)
    return m


@entry("cook-floor-spill", "Floor spill", (20, 52), small="A small splash with two drips.", large="A puddle that covers most of a 1 m tile.", soapy="Foam and bubbles left by the mop.")
def floor_spill(state):
    m = Piece(512, ao=0.02, mat="gloss", rough={"gloss": 0.14})
    big = state != "small"
    R = 0.36 if big else 0.17
    base, lit, dark = ("a9cfd4", "e6f6f5", "7fb0ba") if state != "large" else ("b9824a", "e9c08a", "8f5c2e")

    def pool(R, seed, at=(0, 0), n=44):
        rng = Random(seed)
        f = [rng.uniform(0, tau) for _ in range(4)]
        a = np.arange(n) * tau / n
        k = 1 + 0.12 * np.cos(2 * a + f[0]) + 0.1 * np.cos(3 * a + f[1]) + 0.07 * np.cos(5 * a + f[2]) + 0.04 * np.cos(8 * a + f[3])
        ring = np.column_stack((R * k * np.sin(a), R * k * np.cos(a)))
        rows = [np.column_stack((ring[:, 0] * q, np.full(n, y), ring[:, 1] * q)) for q, y in ((1, 0.0005), (0.985, 0.005), (0.95, 0.0085), (0.86, 0.0095), (0.5, 0.009), (0.0, 0.009))]
        P = np.array(rows)

        def wet(s):
            r = np.hypot(s.x, s.z)
            q = np.interp(np.remainder(np.arctan2(s.x, s.z), tau), np.r_[a, tau], np.r_[k, k[0]]) * R
            t = r / np.maximum(q, 1e-6)
            c = lay(s.fill(base), dark, 0.55 * ease(0.98, 0.7, t) + 0.15 * noise(s.p, 7, seed))
            c = lay(c, lit, 0.75 * ease(0.06, 0.02, np.abs(t - 0.93)))
            glint = np.abs(np.remainder(np.arctan2(s.x, s.z) + 2.3, tau) - pi)
            return lay(c, "ffffff", 0.7 * ease(0.035, 0.015, np.abs(t - 0.74)) * ease(0.55, 0.3, glint))

        with m.at((at[0], 0, at[1])):
            m.grid(np.concatenate((P, P[:, :1]), 1), wet, planar=True)

    if state == "small":
        pool(R, 3)
        pool(0.045, 5, (0.225, 0.09), 20)
        pool(0.028, 6, (-0.2, -0.12), 16)
    elif state == "large":
        pool(R, 9)
        pool(0.06, 5, (0.43, 0.22), 20)
        pool(0.04, 7, (-0.42, 0.26), 18)
        pool(0.045, 8, (-0.2, -0.43), 18)
    else:
        pool(R, 12)
        foam = lambda s: lay(shade(s.fill("eaf6f4"), 0.05 * noise(s.p, 30, 1)), "ffffff", ease(0, 0.9, s.n[:, 1]))  # noqa: E731
        b = m.part()
        b.lathe([(0.05, 0), (0.049, 0.014), (0.037, 0.034), (0.018, 0.045), (0, 0.047)], 13, lambda s: lay(lay(foam(s), "f3c9e0", 0.35 * ease(0.4, 1, np.sin(s.a * 2 + s.y * 60))), "b9dfe8", 0.35 * ease(0.03, 0.0, s.y)))
        rng = Random(6)
        spots = [(-0.12, 0.05, 1.2), (-0.05, 0.1, 1.0), (-0.16, 0.13, 0.8), (-0.05, 0.02, 0.8), (0.14, -0.1, 1.15), (0.2, -0.04, 0.8), (0.09, -0.16, 0.75), (0.2, 0.17, 0.7), (-0.2, -0.14, 0.75), (-0.13, -0.2, 0.55), (0.03, 0.22, 0.6), (0.28, 0.06, 0.5), (-0.27, 0.02, 0.5), (0.02, -0.03, 0.55), (0.12, 0.04, 0.45)]
        for x, z, k in spots:
            m.place(b, (x, 0.006, z), spin(rng.uniform(0, 360)), k)
    return m


@entry("cook-wet-floor-sign", "Wet floor sign", (24, 16), "A yellow A-frame warning of a slippery floor.")
def wet_floor_sign():
    m = Piece(512, ao=0.05, mat="satin")
    h = 0.62
    art = Art(0.3, 0.5, 1300)
    art.poly([(0, 0.21), (0.125, -0.01), (-0.125, -0.01)], "2b2a30").poly([(0, 0.172), (0.094, 0.008), (-0.094, 0.008)], "f7c52f")
    # Someone going over, with splashes.
    art.oval(0.006, 0.112, 0.0135, 0.0135, "2b2a30").line([(0.0, 0.092), (-0.014, 0.058)], "2b2a30", 0.0165)
    art.line([(-0.014, 0.058), (0.022, 0.05), (0.034, 0.024)], "2b2a30", 0.011).line([(-0.014, 0.056), (0.004, 0.034), (0.03, 0.044)], "2b2a30", 0.011)
    art.line([(0.0, 0.09), (0.03, 0.094)], "2b2a30", 0.009).line([(-0.002, 0.088), (-0.034, 0.078)], "2b2a30", 0.009).line([(-0.056, 0.02), (0.054, 0.02)], "2b2a30", 0.0055)
    for i in range(3):
        x = -0.07 + 0.07 * i
        art.poly([(x, -0.065), (x + 0.018, -0.1), (x + 0.012, -0.12), (x, -0.126), (x - 0.012, -0.12), (x - 0.018, -0.1)], "2b2a30")
    yellow = enamel("f2b92a", lit="ffe07c", worn=0.7, chips=0.1, seed=2)
    p = m.part()
    foot, top_ = 0.36, 0.2
    o = np.array([(-foot / 2 + 0.02, 0.0), (-0.08, 0.0), (-0.06, -0.05), (0.06, -0.05), (0.08, 0.0), (foot / 2 - 0.02, 0.0), (foot / 2, -0.03), (top_ / 2 + 0.004, -h + 0.05), (top_ / 2 - 0.03, -h), (-top_ / 2 + 0.03, -h), (-top_ / 2 - 0.004, -h + 0.05), (-foot / 2, -0.03)])
    with p.at((0, 0, 0), FORWARD):
        p.prism(o, [(0.004, -0.012), (0, -0.008), (0, 0.006), (0.004, 0.01)], lambda s: np.where((s.m[:, 1] > 0.6)[:, None], art.over(yellow(s), s.x, -s.z - 0.31), yellow(s)), density=1.3)
    lean = 15
    z = h * sin(np.radians(lean))
    m.place(p, (0, 0, z + 0.004), spin(pitch=-lean))
    m.place(p, (0, 0, -z - 0.004), spin(180) @ spin(pitch=-lean))
    y = h * cos(np.radians(lean))
    m.tube([(-0.085, y - 0.008, 0), (0.085, y - 0.008, 0)], 0.015, ink(), 9, smooth=False)
    m.tube([(-0.05, y - 0.01, 0), (-0.045, y + 0.03, 0), (0, y + 0.042, 0), (0.045, y + 0.03, 0), (0.05, y - 0.01, 0)], 0.0095, yellow, 8, steps=2)
    return m


@entry("cook-broken-plate", "Broken plate", (22, 46), "A blue-rimmed plate in six pieces, with a few chips.")
def broken_plate():
    m = Piece(512, ao=0.03, mat="gloss")
    R = 0.25
    prof = [(0.0, 0.004), (0.14, 0.004), (0.165, 0.011), (0.215, 0.026), (R, 0.034)]
    top_ = [(r, y + 0.011) for r, y in prof]

    def glaze(s):
        r = np.hypot(s.x, s.z)
        c = shade(s.fill("fbf4e4"), 0.02 * noise(s.p, 9, 1))
        for q, w, k in ((0.237, 0.007, 1.0), (0.222, 0.0022, 0.9), (0.15, 0.002, 0.45)):
            c = lay(c, "3f6ea3", k * ease(w, w * 0.55, np.abs(r - q)))
        return c

    raw = lambda s: shade(s.fill("e2cfae"), 0.06 * noise(s.p, 80, 1))  # noqa: E731
    rng = Random(3)
    cuts = np.array([0, 0.9, 1.75, 2.9, 3.9, 5.2, tau])
    rr = np.linspace(0, 1, 6)
    for i in range(6):
        a0, a1 = cuts[i], cuts[i + 1]
        mid = (a0 + a1) / 2
        jag = lambda a, k: a + 0.11 * np.sin(np.linspace(0, 1, len(rr)) * 9 + k * 2.3) * np.sin(pi * np.linspace(0.1, 0.9, len(rr)))  # noqa: E731
        rows_r = np.interp(rr, np.linspace(0, 1, len(prof)), [q[0] for q in prof])
        n = 7
        A = np.linspace(jag(np.full(6, a0), i), jag(np.full(6, a1), (i + 1) % 6), n + 1).T
        rows_r = np.maximum(rows_r, 0.012)
        up = np.stack((rows_r[:, None] * np.sin(A), np.interp(rows_r, *zip(*top_))[:, None] + 0 * A, rows_r[:, None] * np.cos(A)), -1)
        lo = up - (0, 0.011, 0)
        push = 0.03 + rng.uniform(0, 0.05)
        with m.resting(0.0):
            with m.at((push * sin(mid), 0, push * cos(mid)), spin(rng.uniform(-14, 14))):
                c = V(0.14 * sin(mid), 0.012, 0.14 * cos(mid))
                with m.at(c, spin(np.degrees(mid)) @ spin(rng.uniform(-9, 7), rng.uniform(-8, 8), rng.uniform(-7, 7)) @ spin(-np.degrees(mid))):
                    with m.at(-c):
                        m.grid(up, glaze, flip=True, planar=True)
                        m.grid(lo, lambda s: shade(s.fill("ece2cc"), 0.03 * noise(s.p, 9, 2)), density=0.5, planar=True)
                        m.grid(np.array([lo[-1], up[-1]]), "3f6ea3", density=0.6)
                        m.grid(np.array([lo[0], up[0]]), raw, flip=True, density=0.6)
                        m.grid(np.array([lo[:, 0], up[:, 0]]), raw, density=0.6)
                        m.grid(np.array([lo[:, -1], up[:, -1]]), raw, flip=True, density=0.6)
    chip = m.part()
    chip.prism(np.array([(0.018, 0.008), (0.004, -0.018), (-0.016, 0.004), (-0.004, 0.016)]), [(0, 0), (0, 0.008), (0.002, 0.01)], "fbf4e4", bottom=False)
    for i in range(9):
        a, r = i * 2.4 + 0.5, rng.uniform(0.29, 0.38)
        m.place(chip, (r * sin(a), 0, r * cos(a)), spin(rng.uniform(0, 360)), rng.uniform(0.6, 1.4))
    return m


# Rubbish and deliveries


@entry("cook-bin-bag", "Bin bag", (24, 18), "A full black bag tied at the neck.")
def bin_bag():
    m = Piece(512, ao=0.06, mat="satin", rough={"satin": 0.42})

    def sheen(s):
        fold = np.sin(s.a * 13 + 3.2 * noise(s.p, 4.5, 2) + 5 * s.y)
        c = lay(s.fill("33323c"), "1f1e26", 0.7 * ease(0.2, -0.8, fold))
        c = lay(c, "6e6d80", 0.6 * ease(0.62, 1.0, fold) * ease(-0.5, 0.6, noise(s.p, 8, 5)))
        return shade(c, 0.08 * s.n[:, 1])

    def bulge(a, r, y):
        k = 1 + 0.045 * np.sin(3 * a + 1) + 0.03 * np.sin(5 * a + 8 * y) + 0.028 * np.sin(13 * a + 5 * y) * ease(0.05, 0.4, y) + 0.09 * np.sin(8 * a) * ease(0.4, 0.5, y)
        return r * k, y + 0.012 * np.sin(4 * a + 2) * ease(0.3, 0.1, y) * (r > 0.01) * (y > 0.01)

    m.lathe(curve([(0, 0.004), (0.12, 0.003), (0.2, 0.03), (0.235, 0.12), (0.225, 0.22), (0.18, 0.32), (0.11, 0.4), (0.045, 0.45), (0.036, 0.468)], 2), 44, sheen, shape=bulge)
    m.lathe(curve([(0.036, 0.464), (0.05, 0.49), (0.085, 0.53), (0.1, 0.565)], 2), 44, sheen, shape=lambda a, r, y: (r * (1 + 0.16 * np.sin(8 * a + 1) * ease(0.47, 0.56, y)), y + 0.02 * np.sin(3 * a) * ease(0.48, 0.56, y)), mat="leaf")
    ring = np.linspace(0, tau, 15)[:-1]
    m.tube([(0.042 * sin(q), 0.466 + 0.004 * sin(2 * q), 0.042 * cos(q)) for q in ring], 0.0125, CHERRY, 7, closed=True)
    for k in (-1, 1):
        m.tube([(0.01 * k, 0.468, 0.044), (0.05 * k, 0.475, 0.075), (0.075 * k, 0.44, 0.095)], [0.009, 0.008, 0.01], CHERRY, 6, steps=2, squash=0.5)
    return m


def carton(m, w, h, d, *, mark="burger", lid=True, seed=0, tape="e9dcae"):
    """A taped cardboard carton standing on the origin."""
    art = Art(0.3, 0.2, 900)
    if mark:
        ICONS[mark](art, 0, 0, 0.066, "7a4a26")
    label = Art(0.12, 0.08, 1300).rect(0, 0, 0.11, 0.07, "fbf3dc", 0.006).rect(-0.03, 0.012, 0.034, 0.024, CHERRY, 0.003).line([(0.0, 0.018), (0.042, 0.018)], "6a5a4a", 0.004).line([(0.0, 0.006), (0.03, 0.006)], "6a5a4a", 0.004)
    for i in range(9):
        label.rect(-0.042 + 0.0105 * i, -0.02, 0.003 + 0.003 * (i % 3 == 0), 0.018, "3a332e")

    def board(s):
        c = shade(s.fill(CARD), 0.045 * noise(s.p, 5, seed) + 0.03 * noise(s.p, (6, 90, 6), seed + 1))
        c = lay(c, "e8c088", 0.6 * ease(0.009, 0.002, s.edge) * (0.6 + 0.4 * noise(s.p, 20, seed + 2)))
        front = s.m[:, 2] > 0.7
        c = np.where(front[:, None], art.over(c, s.x + 0.0, s.y - h * 0.48, 0.85), c)
        c = np.where((s.m[:, 0] > 0.7)[:, None], label.over(c, -s.z + d * 0.16, s.y - h * 0.62), c)
        up = np.abs(s.m[:, 1]) > 0.7
        seam = lay(c, "8a6236", 0.7 * ease(0.003, 0.001, np.abs(s.z)) * up)
        strip = (np.abs(s.z) < 0.028) * (up | ((np.abs(s.m[:, 0]) > 0.7) & (s.y > h - 0.075)))
        return lay(seam, tape, 0.75 * strip)

    if lid:
        m.box((0, 0, 0), (w, h, d), board, 0.006, density=1.0)
    return board


@entry("cook-delivery-box", "Delivery box", (28, 28), closed="A taped carton with a burger stamped on the front. The top socket is the lid.", open="The flaps are open and the box is empty. The inside socket is the floor of the box.")
def delivery_box(state):
    m = Piece(512, ao=0.1, mat="matt")
    w, h, d, t = 0.5, 0.34, 0.4, 0.008
    if state == "closed":
        carton(m, w, h, d)
        m.socket("top", (0, h, 0))
        return m
    board = carton(m, w, h, d, lid=False)
    inner = lambda s: shade(s.fill("b98a54"), 0.04 * noise(s.p, 6, 3) + 0.03 * np.sin(s.p[:, 0] * 420))  # noqa: E731
    ring = [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)]
    q = [(-w / 2 + t, d / 2 - t), (w / 2 - t, d / 2 - t), (w / 2 - t, -d / 2 + t), (-w / 2 + t, -d / 2 + t)]
    wall = lambda o, a, b: np.array([[(x, y, z) for x, z in [*o, o[0]]] for y in (a, b)])  # noqa: E731
    m.grid(wall(ring, 0, h), board, crease=20)
    m.grid(wall(q, t, h), inner, crease=20, flip=True)
    m.grid(np.array([[(x, h, z) for x, z in [*o, o[0]]] for o in (ring, q)]), "e2b880", crease=20, density=0.6)
    m.flat(q, t, inner)
    m.flat(ring, 0, inner, down=True, density=0.3)
    for (x, z), yaw, long, fold, L in (((0, d / 2), 0, w - 0.01, 122, d / 2 - 0.01), ((0, -d / 2), 180, w - 0.01, 136, d / 2 - 0.01), ((w / 2, 0), 90, d - 0.016, 108, 0.17), ((-w / 2, 0), -90, d - 0.016, 126, 0.17)):
        with m.at((x, h - 0.001, z), spin(yaw) @ spin(pitch=fold - 180)):
            m.box((0, 0, L / 2 - 0.004), (long, t * 0.8, L), lambda s: lay(shade(s.fill(CARD), 0.05 * noise(s.p, 6, 5)), "e8c088", 0.6 * ease(0.01, 0.002, s.edge)), 0.002)
    m.socket("inside", (0, t, 0))
    return m


@entry("cook-delivery-stack", "Delivery stack", (28, 22), "Three cartons, a sack of flour and a crate of bottles waiting to be unpacked. Fits one 1 m tile.")
def delivery_stack():
    m = Piece((1024, 1024), ao=0.12, mat="matt", floor=True)
    with m.at((-0.18, 0, -0.16), spin(3)):
        carton(m, 0.54, 0.36, 0.42, mark="pizza", seed=1)
    with m.at((-0.2, 0.36, -0.17), spin(-6)):
        carton(m, 0.46, 0.27, 0.36, mark="burger", seed=4)
    with m.at((-0.22, 0.63, -0.18), spin(12)):
        carton(m, 0.3, 0.2, 0.26, mark="fish", seed=7)

    def sack(s):
        c = shade(s.fill("efe3c6"), 0.05 * noise(s.w, 7, 2) + 0.03 * noise(s.w, 90, 1, 1))
        front = s.m[:, 2] > 0.3
        wheat = Art(0.2, 0.2, 900).line([(0, -0.07), (0, 0.05)], "2f8a80", 0.007)
        for k in (-1, 1):
            for i in range(4):
                y = -0.02 + 0.026 * i
                wheat.poly([(k * 0.004, y), (k * 0.026, y + 0.016), (k * 0.022, y + 0.034), (k * 0.005, y + 0.018)], "2f8a80")
        c = np.where(front[:, None], wheat.over(c, s.x, s.y - 0.23), c)
        return lay(c, "b9a27a", 0.5 * ease(0.06, 0.0, s.y))

    m.pillow((0.29, 0, -0.17), (0.34, 0.46, 0.26), sack, n=26, rows=12, square=0.7, puff=0.42, R=spin(-10))
    m.lathe(curve([(0.05, 0.43), (0.04, 0.455), (0.07, 0.49), (0.085, 0.51)], 2), 26, lambda s: shade(s.fill("e6d7b4"), 0.12 * np.sin(s.a * 11)), at=(0.29, 0, -0.17), shape=lambda a, r, y: (r * (1 + 0.13 * np.sin(11 * a) * ease(0.44, 0.5, y)), y), mat="leaf")
    m.tube([(0.29 + 0.046 * sin(q), 0.452, -0.17 + 0.046 * cos(q)) for q in np.linspace(0, tau, 13)[:-1]], 0.009, CHERRY, 6, closed=True)
    # A low slatted crate of bottles.
    with m.at((0.12, 0, 0.25), spin(5)):
        pine = timber("d0995a", along="x", seed=6)
        side = timber("d0995a", along="z", seed=7)
        for z in (-0.13, 0.13):
            for y in (0.03, 0.115):
                m.box((0, y, z), (0.46, 0.065, 0.016), pine, 0.004)
        for x in (-0.222, 0.222):
            for y in (0.03, 0.115):
                m.box((x, y, 0), (0.016, 0.065, 0.25), side, 0.004)
            for z in (-0.112, 0.112):
                m.box((x * 0.94, 0, z), (0.03, 0.185, 0.03), timber("b57f42", along="y", seed=8), 0.004)
        m.box((0, 0.022, 0), (0.44, 0.014, 0.25), pine, 0.003)
        b = m.part()
        b.lathe([(0, 0.036), (0.034, 0.036), (0.038, 0.044), (0.038, 0.15), (0.03, 0.185), (0.0145, 0.21), (0.0145, 0.25), (0.018, 0.252), (0.018, 0.268), (0, 0.27)], 12, lambda s: lay(lay(s.fill("ffffff"), "fff6dc", ease(0.076, 0.08, s.y) * ease(0.136, 0.132, s.y)), "3a332e", s.y > 0.25), mat="gloss")
        for i in range(8):
            m.place(b, (-0.16 + 0.107 * (i % 4), 0, -0.058 + 0.116 * (i // 4)), spin(40 * i), tint=("6f9a4a", "8a4a2a", "6f9a4a", "c9862f")[(i + i // 4) % 4])
    m.socket("top", (-0.22, 0.83, -0.18))
    return m


@entry("cook-hand-truck", "Hand truck", (28, 16), "A cherry red sack truck with rubber tyres. Boxes ride at the load socket. The Roll clip turns the wheels.", scale="life")
def hand_truck():
    m = Piece(512, ao=0.07, mat="gloss")
    red, t = coat(CHERRY, 4), 0.018
    for x in (-1, 1):
        m.tube([(x * 0.19, 0.03, 0.02), (x * 0.19, 0.6, 0.0), (x * 0.19, 1.02, -0.012), (x * 0.185, 1.14, -0.05), (x * 0.17, 1.17, -0.12)], t, red, 10, steps=3)
        m.tube([(x * 0.176, 1.16, -0.098), (x * 0.165, 1.176, -0.19)], 0.024, ink(), 10, smooth=False)
        m.tube([(x * 0.19, 0.36, 0.008), (x * 0.19, 0.15, -0.13)], 0.012, red, 8, smooth=False)
    for y in (0.28, 0.52, 0.76, 0.98):
        z = 0.012 - 0.012 * y
        m.tube([(-0.19, y, z), (-0.06, y, z - 0.03), (0.06, y, z - 0.03), (0.19, y, z)], 0.0125, red, 8, steps=2)
    m.box((0, 0.012, 0.105), (0.46, 0.016, 0.24), chrome(), 0.005, mat="steel")
    m.box((0, 0.02, 0.0), (0.46, 0.085, 0.016), chrome(), 0.005, mat="steel")
    m.tube([(-0.23, 0.13, -0.135), (0.23, 0.13, -0.135)], 0.0115, chrome(), 8, mat="steel", smooth=False)
    wheel = m.part()
    R = 0.13

    def tyre(s):
        c = shade(s.fill("37363f"), 0.05 * noise(s.p, 20, 1))
        return lay(c, "1f1e25", 0.6 * (np.abs(s.m[:, 1]) < 0.5) * (np.sin(s.a * 34) > 0.2))

    wheel.lathe([(0.082, -0.026), (0.112, -0.03), (0.126, -0.022), (R, -0.008), (R, 0.008), (0.126, 0.022), (0.112, 0.03), (0.082, 0.026)], 22, tyre, mat="satin")
    hub = lambda s: lay(coat("f0dcae", 5)(s), "a88f5c", 0.7 * ease(0.013, 0.009, np.hypot(s.r - 0.052, (np.remainder(s.a / (tau / 5), 1) - 0.5) * 0.05)))  # noqa: E731
    wheel.lathe([(0, -0.034), (0.024, -0.034), (0.03, -0.02), (0.07, -0.014), (0.084, -0.022)], 20, hub)
    wheel.lathe([(0.084, 0.022), (0.07, 0.014), (0.03, 0.02), (0.024, 0.034), (0, 0.034)], 20, hub)
    tracks = {}
    for x, name in ((-0.255, "Left wheel"), (0.255, "Right wheel")):
        with m.joint(name, (x, R, -0.135)):
            m.place(wheel, (x, R, -0.135), ON_SIDE)
        tracks[name] = {"rotation": [(0.15 * i, 0, 45 * i, 0) for i in range(9)]}
    m.clip("Roll", tracks)
    m.socket("load", (0, 0.028, 0.11))
    return m

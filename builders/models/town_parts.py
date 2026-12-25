"""Components for town_life.py. Elevations look along +Z, from pavement level."""

from math import atan, degrees

import numpy as np
import streets as s
import thimblewick as t
import town_finish as finish
from mesh import Mesh, V, X, Z, rot, tint
from shops import shop_door
from thimblewick import (
    BOTH,
    CUT,
    DARK,
    GOLD,
    HONEY,
    INK,
    IRON,
    LIME,
    LINEN,
    OAK,
    STONE,
    TEAL,
    disc,
    flowerbox,
    panel,
    porthole,
    window,
)

SLATE, CLAY, COPPER, PLUM = "435676", "b54727", "267673", "744451"
BRICK, ROSE, SAND, SAGE = "ac5940", "e49775", "e0ae6f", "9eaf86"
GREEN, BLUE, BERRY = "397246", "285886", "91243b"
COOL, WARM = "7ba3af", "ffd181"


class Block:
    """Build one volume and keep the four elevations editable in wall coordinates."""

    def __init__(
        self,
        w,
        d,
        h,
        rise,
        tiles=CLAY,
        wall=LIME,
        style="cross",
        *,
        sweep=0.35,
        bands=(),
        wood=OAK,
        rows=None,
        base=0,
        post_inset=0.045,
    ):
        self.w, self.d, self.h, self.peak = w, d, h, h + rise
        self.f, self.r, self.b, self.l = (Mesh() for i in range(4))
        self.sides = (self.l, self.r)
        self.ends = (self.f, self.b)
        self.walls = (self.f, self.r, self.b, self.l)
        m = self.m = Mesh()
        self.style = style
        self.wall_color, self.tiles, self.bands = wall, tiles, bands
        self.profile = self.hip = None
        if style in ("hip", "mansard", "flat"):
            m.box((0, (h + base) / 2, 0), (w, h - base, d), wall, skip="y")
            if style == "flat":
                m.box((0, h + 0.04, 0), (w + 0.22, 0.15, d + 0.22), tiles)
            else:
                self.hip = finish.Hip(
                    w + 0.68,
                    d + 0.68,
                    h + 0.19,
                    rise,
                    tiles,
                    rows=rows or 7,
                    break_at=3 / 7 if style == "mansard" else 0,
                )
                self.hip.draw(m)
        else:
            across = style == "cross"
            span = d if across else w
            a = span / 2 + 0.37
            profile = s.curve(a, h + 0.123, rise + h + 0.123, rows or max(6, round(a / 0.41)), sweep)
            # Set the plate height at the wall, independent of overhang and slope.
            diff = np.interp(span / 2, *np.array(profile[::-1]).T) - 0.123 - h
            profile = [(x, y - diff) for x, y in profile]
            self.profile = profile
            self.peak = profile[-1][1]
            finish.pitched(m, w, d, profile, tiles, wall, across, base + 0.03)
        self.shell_end = len(m.faces)
        finish.ashlar(m, w + 0.127, d + 0.127, 0.28, base + 0.14)
        m.box((0, base + 0.342, 0), (w + 0.09, 0.136, d + 0.09), wood)
        for x in BOTH:
            for z in BOTH:
                u = x * (w / 2 - post_inset)
                v = z * (d / 2 - 0.045)
                m.box((u, (base + h) / 2, v), (0.224, h - base - 0.095, 0.224), wood)
                m.box((u, base + 0.302, v), (0.285, 0.31, 0.285), CUT if wood == OAK else wood)
        for y in (*bands, h - 0.12):
            m.box((0, y, 0), (w + 0.169, 0.19, d + 0.169), wood)
            m.box(
                (0, y - 0.087, 0), (w + 0.209, 0.062, d + 0.209), CUT if wood == OAK else tint(wood, 1.18)
            )
        self.trim_end = len(m.faces)

    def finish(self):
        m = Mesh(ao=0.19).put(self.m)
        for i, wall in enumerate(self.walls):
            t.elevation(m, wall, 90 * i, (self.w if i % 2 else self.d) / 2)
        return m

    def knees(self, *walls, reach=0.648, rise=0.589, inset=0.126):
        """Short pegged braces carry the wall plate from the corner posts."""
        for wall in walls:
            half = (self.w if wall in self.ends else self.d) / 2
            for k in BOTH:
                finish.cut_beam(
                    wall, k * (half - inset), self.h - rise - 0.135, 0.137, rise, reach, -k, d=0.161
                )

    def stack(self, x, z, pots=True, extra=0.53):
        finish.stack(self.m, x, z, self.h - 0.16, self.peak + extra, pots)

    def attic(self, ends=None, r=0.36):
        for a in ends or (self.sides if self.style == "cross" else self.ends):
            porthole(a, 0, self.h + 0.44 * (self.peak - self.h), 0.108, r, True, False)
            span = self.d if self.style == "cross" else self.w
            for k in BOTH:
                a.beam(
                    V(k * span * 0.32, self.h - 0.04, 0.039),
                    V(k * span * 0.21, self.h + 0.39 * (self.peak - self.h), 0.039),
                    0.114,
                    0.12,
                    OAK,
                    Z,
                )


def entry(a, x, c=TEAL, kind="round", w=1.04):
    if kind == "round":
        s.round_door(a, x, 0.148, w, 2.37, c)
    elif kind == "shop":
        shop_door(a, x, 0.148, c, False, w)
    else:
        t.door(a, x, 0.148, w, 2.08, c, kind == "service")
    panel(a, x, 0.067, 0.58, w + 0.295, 0.134, 0.516, STONE)
    panel(a, x, 0.124, 0.541, w + 0.243, 0.058, 0.56, "d6b996")


def sash(a, x, y, w=1, h=1.26, c=WARM, paint=None, box=False, loose=0):
    start = len(a.faces)
    window(a, x, y, w, h, paint, False, c, 3 if h > 1.5 else 2)
    if loose:
        # A shutter hangs by its top hinge. Tip out from the wall as it drops.
        side = np.sign(loose)
        width = min(w * 0.247, 0.31)
        u = x + side * (w / 2 + width / 2 + 0.035)
        hinge = V(u - side * 0.361 * width, y + h * 0.31, 0.068)
        part = Mesh()
        lights = a.faces[start:]
        del a.faces[start:]
        for face in lights:
            p = face[0]
            if np.max(abs(p[:, 0] - u)) <= width / 2 + 0.0001:
                part.faces.append(face)
            else:
                a.faces.append(face)
        turn = rot(loose, Z) @ rot(-7, X)
        a.put(part, hinge - turn @ hinge, turn)
    if box:
        flowerbox(a, x, y - h / 2 - 0.21, w, True)


def row(a, xs, y=1.57, w=1, h=1.26, **kw):
    for x in xs:
        sash(a, x, y, w, h, **kw)


def service(b, xs=(-1.65, 1.65), c=TEAL, door=True, side=(-1.08, 1.08), y=1.53):
    if door:
        entry(b.b, 0, c, "service")
    row(b.b, xs, y)
    for a in b.sides:
        row(a, side, y, c=COOL)


def pilaster(a, x, h, c=OAK, y=0.33):
    panel(a, x, (y + h) / 2, 0.13, 0.154, h - y, 0.173, c)
    for v in [y + 0.075, h - 0.088]:
        panel(a, x, v, 0.154, 0.22, 0.162, 0.189, tint(c, 1.18))


def canopy(a, x, w, y, reach, c, posts=(), fall=0.42, rows=4, base=0.02):
    """A sloping boarded porch, outer edge on brackets or braced posts."""
    slope = fall / reach
    pitch = rot(degrees(atan(slope)), X)
    scale = (1 + slope**2) ** 0.5
    a.box((x, y + fall / 2 - 0.09, reach / 2 - 0.026), (w, 0.155, (reach + 0.055) * scale), OAK, R=pitch)
    for i in range(rows):
        z = reach * (i + 0.5) / rows
        a.box(
            (x, y + fall - z * slope + 0.025, z),
            (w + 0.009 + i * 0.012, 0.093, reach / rows * scale),
            tint(c, 1 - i % 3 * 0.056),
            R=rot(degrees(atan(slope)) + 6, X),
        )
    z = reach - 0.17
    panel(a, x, y - 0.185, reach - 0.062, w - 0.09, 0.18, 0.205, CUT)
    for u in posts or (x - w / 2 + 0.22, x + w / 2 - 0.22):
        if posts:
            a.box((u, (base + y - 0.2) / 2, z), (0.16, y - 0.2 - base, 0.16), INK)
            a.box((u, base + 0.19, z), (0.26, 0.41, 0.26), STONE)
            for v in (base + 0.46, y - 0.35):
                a.box((u, v, z), (0.217, 0.107, 0.217), GOLD)
            for k in BOTH:
                if abs(u + k * 0.44 - x) < w / 2:
                    a.beam(V(u, y - 0.7, z), V(u + k * 0.45, y - 0.195, z), 0.094, 0.095, INK, Z)
        else:
            a.beam((u, y - 0.68, 0), (u, y - 0.168, z), 0.11, 0.117, OAK, X)


def badge(a, x, y, r, color, icon, z=0.175, *, hanging=False):
    """Enamel disc, with a relief motif drawn in a unit circle."""
    p = Mesh()
    disc(p, 0, 0, 0, 1, DARK, 20, z / r if hanging else max(0.45, z / r + 0.02))
    disc(p, 0, 0, 0.054, 0.93, GOLD, 20, 0.096)
    disc(p, 0, 0, 0.09, 0.85, color, 20, 0.064)
    icon(p)
    a.put(p, V(x, y, z), scale=r)


def line(a, x, y, u, v, c=LINEN, w=0.08, z=0.155):
    a.beam((x, y, z), (u, v, z), w, 0.076, c, Z)


def store(a, x, w, c=TEAL, y=0.53, h=1.73):
    """Recessed display glazing with a low timber stallboard and brass sill."""
    panel(a, x, (y + h + 0.38) / 2, 0.125, w + 0.218, y + h - 0.38, 0.15, c)
    t.light(a, x, y + h / 2, 0.173, w, h, "ffda8a", round(w / 0.54), 2)
    panel(a, x, y - 0.028, 0.366, w + 0.25, 0.132, 0.394, CUT)
    panel(a, x, y + h + 0.044, 0.263, w + 0.33, 0.129, 0.29, c)
    for k in BOTH:
        u = x + k * (w / 2 + 0.066)
        panel(a, u, y + h / 2, 0.206, 0.109, h, 0.13, c)
        t.stud(a, u, y + 0.18, 0.24)


def fruit(a, x, z, w, colors):
    """Produce in divided bins. The diamond is inlaid into the stall front."""
    panel(a, x, 0.395, z + 0.345, w, 0.724, 0.703, DARK)
    n = round(w / 0.27)
    t.boards(a, x, 0.397, z + 0.379, w - 0.03, 0.673, TEAL, n)
    for y in (0.12, 0.717):
        panel(a, x, y, z + 0.408, w + 0.055, 0.11, 0.762, HONEY)
    for i in range(4):
        a.box((x + w * (i / 3 - 0.5), 0.776, z), (0.064, 0.174, 0.773), CUT)
    for i, c in enumerate(colors):
        u = x + w * (i - 1) / 3
        for j in range(3):
            for k in BOTH:
                a.lathe(
                    V(u + w * (j - 1) / 10, 0.831, z + k * 0.159),
                    [(0.107, -0.085), (0.146, 0.047), (0.089, 0.157)],
                    6,
                    c,
                    caps=(False, True),
                )
    a.box((x, 0.402, z + 0.403), (0.285, 0.285, 0.056), GOLD, R=rot(45, Z))


def cart_gate(a, x, w, h, c, base=0.035):
    """Double coach doors with glazed top lights, diagonal braces and ironwork."""
    panel(a, x, base + h / 2, 0.094, w + 0.27, h + min(0.095, 2 * base - 0.016), 0.131, DARK)
    panel(a, x, base + h + 0.113, 0.175, w + 0.44, 0.176, 0.207, CUT)
    for k in BOTH:
        u = x + k * w / 4
        t.boards(a, u, base + h / 2, 0.139, w / 2 - 0.025, h, c, 6)
        t.light(a, u, base + h - 0.529, 0.182, w / 2 - 0.173, 0.587, WARM, 3, 1)
        for v in (base + 0.205, base + h - 0.941):
            panel(a, u, v, 0.215, w / 2 - 0.096, 0.14, 0.098, tint(c, 1.17))
            panel(a, u + k * w * 0.154, v, 0.248, w * 0.17, 0.089, 0.053, IRON)
        a.beam(
            (u + k * (w / 4 - 0.11), base + 0.214, 0.169),
            (u - k * (w / 4 - 0.11), base + h - 0.968, 0.169),
            0.11,
            0.08,
            tint(c, 1.15),
            Z,
        )
        disc(a, x + k * 0.113, base + h * 0.45, 0.244, 0.068, GOLD, 7, 0.12)

"""Alternate conditions for the town set. The original plans supply the
windows, doors, trim, signs and roof profiles. Wall coordinates face +Z.
"""

from itertools import pairwise
from math import cos, pi, sin
from random import Random
from typing import NamedTuple

import numpy as np
import thimblewick
import town_finish as finish
import town_homes
import town_shops
import town_square
import town_trades
from mesh import Mesh, V, X, Y, Z, mix, rgb, rot, tint, unit
from thimblewick import BOTH, CUT, DARK, OAK
from town_finish import Sweep, fold
from town_patina import (
    batten,
    clinker,
    crack,
    glass,
    missing_render,
    moss,
    offcut,
    scramble,
    shatter,
    sprig,
    stain,
    tuft,
    wash,
)


class Plan(NamedTuple):
    draw: object
    seed: int
    door: float
    wood: float
    side: int
    wild: bool = False


PLANS = {
    "post-office": Plan(town_square.post_office, 6, 0, 1.21, 1, True),
    "grocery": Plan(town_square.grocery, 2, -2.478, 1.04, 1),
    "engine-shed": Plan(town_trades.engine_shed, 73, 0, 4.775, 1, True),
    "garden-bungalow": Plan(town_homes.bungalow, 18, -0.687, 1.044, -1, True),
    "signal-box": Plan(town_trades.signal_box, 29, -2.247, 1.032, -1, True),
    "bookshop": Plan(town_shops.bookshop, 72, -1.179, 0.937, -1, True),
    "florist": Plan(town_square.florist, 53, 1.413, 1.04, -1, True),
    "apartments": Plan(town_square.apartments, 5, 0, 1.19, 1),
    "villa": Plan(town_homes.villa, 88, 0, 1.396, 1, True),
    "wheelwright": Plan(town_trades.wheelwright, 35, -1.323, 3.103, 1),
}


def states(key):
    return ("neglected", "derelict", "ruined") + (("overgrown",) if PLANS[key].wild else ())


def submesh(src, test, at=None, rotation=None, offset=None):
    """Move an entire fitting about one hinge, leaving the backing wall put."""
    keep, part = [], Mesh()
    for face in src.faces:
        (part.faces if test(face[0]) else keep).append(face)
    src.faces = keep
    if rotation is not None:
        src.put(part, at - rotation @ at + (offset if offset is not None else 0), rotation)
    return part


def defects(b, key, spec, state):
    """Wear accumulates in the same corners through successive states."""
    heavy = state == "derelict"
    rng = Random(spec.seed)
    side = spec.side
    for j, a in enumerate(b.walls):
        half = (b.d if j % 2 else b.w) * 0.5
        k = side if j < 2 else -side
        x = k * (half - 0.761)
        stain(a, x, 0.403, 1.017, 0.395 if not heavy else 0.601, tint(b.wall_color, 0.637))
        missing_render(a, rng, x, 0.423, 0.83, 3 if heavy else 2, key == "engine-shed")
        crack(a, rng, -k * (half - 0.397), b.h - 0.23, 1.064 if heavy else 0.632, -k * 18)
        if j in (0, 1 if side == 1 else 3):
            x0 = k * (half - 0.433)
            stain(a, x0, b.h - 0.887, 0.577, 0.701, tint(b.wall_color, 0.772))
            missing_render(a, rng, x0, b.h - 1.151, 0.529, 4 if heavy else 3)
            crack(a, rng, x0 - k * 0.16, b.h - 1.104, 0.776, -8 * k)
            if not j:
                sprig(a, V(k * (half - 0.334), 0, 0.282), rng, 0.814)
        if heavy:
            missing_render(a, rng, -k * (half - 1.03), 0.49, 1.237, 4)
            crack(a, rng, k * (half - 0.422), 1.966, 1.1, k * 13)
        # Face the front room and the nearest return with a broken light.
        panes = list(glass(a))
        panes.sort(key=lambda p: p[0] * -k + p[1] * 0.143)
        for i, p in enumerate(panes):
            x, y, z, w, h, c = p
            if heavy:
                archway = w > 3.15
                cover = (
                    (i == 0 or (j == 0 and i in (2, 5)) or archway)
                    and z < 0.85
                    and h > 0.833
                    and (j == 0 or j == (1 if side == 1 else 3))
                )
                if z < 0.2 and y < 2 and key == "bookshop" and j == 0:
                    cover = False
                shatter(a, p, rng, True, cover)
            elif i == 0 and j != 2:
                shatter(a, p, rng, False)
                if j == 0 and h > 0.81 and key not in ("garden-bungalow", "bookshop"):
                    batten(a, rng, x, y + h * 0.142, z + 0.134, min(w + 0.19, 1.85), -9 * spec.side, 0.147)
                    for t0 in BOTH:
                        u = x + t0 * min(w * 0.44, 0.816)
                        a.box(
                            (u, y + h * 0.142 - 0.13 * t0 * spec.side, z + 0.061),
                            (0.123, 0.245, 0.143),
                            OAK,
                        )
            elif i == 1 and j % 2:
                c[:] = rgb("92816c")
        # In deep porches the grass starts beyond the floor.
        reach = 0.184
        if j == 0:
            reach = {"garden-bungalow": 2.17, "villa": 0.215, "florist": 1.278, "bookshop": 0.833}.get(
                key, 0.246
            )
        u = k * (half - 0.325)
        tuft(a, rng, V(u, 0, reach), 0.774 if heavy else 0.623, 7, j % 2)
        if not heavy and not j:
            # Let clematis run wild below the empty first-floor boxes.
            scramble(a, rng, u + 0.129 * k, 0, reach + 0.035, 0.311, 0.386, "66642d")
            sprig(a, V(u - 0.185 * k, 0, reach + 0.194), rng, 0.801)
            moss(a, V(k * (half - 0.432), b.h - 0.167, 0.099), 0.131, spec.seed, Z)
        if heavy or not j:
            tuft(a, rng, V(u - 0.317 * k, 0, reach + 0.075), 0.446, 7)
        if heavy:
            clinker(
                a,
                rng,
                x=k * (half - 1.069),
                y=0,
                z=reach
                + 0.291
                + (0.61 if key == "wheelwright" and j == 1 else 0)
                + ({"bookshop": 0.116, "villa": 0.887, "wheelwright": 0.671}.get(key, 0) if j == 0 else 0),
                n=2,
                stone=j % 2,
            )
            tuft(a, rng, V(-u, 0, reach + 0.069), 0.497, 6, True)
        else:
            clinker(
                a,
                rng,
                u * 0.85,
                0,
                reach + 0.232 + ({"villa": 0.913, "wheelwright": 0.195}.get(key, 0) if not j else 0),
                2,
                0.67,
            )
    # Keep all door planks bearing on a frame and out of the trim.
    if heavy:
        z = {
            "grocery": 0.303,
            "bookshop": 0.31,
            "garden-bungalow": 0.314,
            "apartments": 0.308,
            "engine-shed": 0.47,
            "signal-box": 0.227,
            "wheelwright": 0.30,
            "villa": 0.336,
        }.get(key, 0.261)
        y = 3.89 if key == "signal-box" else 1.147
        n = 2 if key in ("engine-shed", "wheelwright") else 1
        span = spec.wood / n
        for j in range(n):
            x = spec.door + span * (j - (n - 1) / 2)
            for k in BOTH:
                b.f.box((x + k * span * 0.348, y, z - 0.092), (0.107, 1.438, 0.19), CUT)
            batten(b.f, rng, x, y + 0.248, z, span + (0.147 if n == 1 else -0.062), -7 + j * 14, 0.214)
            batten(
                b.f, rng, x, y - 0.275, z + 0.008, span + (0.141 if n == 1 else -0.064), 8 - j * 21, 0.207
            )
            batten(
                b.f,
                rng,
                x,
                y - 0.034,
                z + 0.087,
                span * (1.279 if n == 1 else 1.057),
                -43 if n == 1 else 31 - 61 * j,
                0.182,
            )
    # Loose tiles and split boards at the corners, clear of the approach.
    u = b.w * side * 0.376
    z = {
        "grocery": 1.354,
        "garden-bungalow": 2.756,
        "villa": 1.712,
        "florist": 1.409,
        "bookshop": 1.723,
        "signal-box": 1.986,
        "engine-shed": 2.127,
        "wheelwright": 1.393,
    }.get(key, 0.873)
    if heavy:
        offcut(b.f, rng, u * (0.837 if key == "engine-shed" else 0.56), z + 0.334, -side * 14, 1.421)
        offcut(b.b, rng, u * 0.698, 1.062, side * 6, 1.126)
    else:
        clinker(b.f, rng, u - side * 0.836, 0, z + 0.274, 3, 0.79)


def character(b, key, heavy):
    """Small, site-specific failures at the shop fronts."""
    a = b.f
    if key == "post-office":
        at = V(-1.74, 0, 0.684)
        angle = -9 if heavy else -4
        # A loosened pillar box settles onto its outermost toe.
        submesh(
            a,
            lambda p: p[:, 2].min() > 0.25 and p[:, 0].max() < -1.216 and p[:, 1].max() < 1.68,
            at,
            rot(angle, Z),
            Y * 0.345 * sin(abs(angle) * pi / 180),
        )
    if key == "bookshop":
        at = V(-1.879, 3.012, 1.089)
        submesh(
            a,
            lambda p: (
                p[:, 2].min() > 0.27
                and p[:, 0].max() < -1.46
                and p[:, 1].min() > 2
                and p[:, 1].max() < 3.129
            ),
            at,
            rot(27 if heavy else 9, X),
        )
    if key == "signal-box":
        at = V(-3.118, 5.251, 1.52)
        submesh(
            a,
            lambda p: p[:, 1].min() > 4.3 and p[:, 2].min() > 1.4 and p[:, 0].max() < -2.26,
            at,
            rot(36 if heavy else 18, Z),
        )
    if not heavy and key not in ("post-office", "engine-shed", "grocery", "florist"):
        # Stray growth trails from the plate at the corner.
        side = -1 if key in ("signal-box", "garden-bungalow", "villa") else 1
        u = side * (b.w / 2 - 0.087)
        h = b.h - 0.21
        thimblewick.vine(
            a,
            [
                V(u + 0.052 * sin(i * 2), h - i * 0.248, 0.079 if i == 0 else 0.149 + 0.027 * cos(i))
                for i in range(7)
            ],
            far=True,
            berry="885931",
        )
    if key == "engine-shed":
        # Cover the lower corner of the big arched lights.
        for i, wall in enumerate(b.sides):
            rng = Random(61 + i)
            for p, c, uv, norm, n, g in wall.faces:
                if len(p) > 8 and abs(p[:, 2].mean() - 0.118) < 0.002:
                    c[:] = rgb("413634" if heavy else "997a55")
            for x in [-3.553, 1.177] if heavy else [1.177]:
                shatter(wall, (x, 2.239, 0.118, 1.619, 1.725, np.zeros((4, 3))), rng, heavy, heavy)
    if key in ("florist", "grocery"):
        reach = 1.104 if key == "florist" else 1.409
        start, step = (
            (-0.787 - 2.779 / 2, 2.779 / 7) if key == "florist" else (0.901 - 4.837 / 2, 4.837 / 11)
        )

        # Let canvas go in the middle. The peak and the front roller stay up.
        def missing(p):
            i = round((p[:, 0].mean() - start) / step - 0.5)
            return (
                i in ((1, 2, 4) if heavy else (2,))
                and np.ptp(p[:, 0]) < step + 0.01
                and p[:, 2].min() > reach * 0.405
                and p[:, 1].min() > 2.10
            )

        submesh(a, missing)
    if key == "wheelwright":
        at = V(0, 4.458, 0)
        submesh(
            a,
            lambda p: p[:, 1].min() > 3.54 and p[:, 1].max() < 5.398 and p[:, 2].min() > 0.016,
            at,
            rot(-15 if heavy else -7, Z),
        )


def age_signs(b, key, heavy):
    for m in b.walls:
        for p, c, _, _, _, _ in m.faces:
            # Wick lamps have gone out, and the flower boxes are dry.
            r, g, a = c[0]
            if len(p) >= 7 and (r > 215 and g > 161 and a < 163 or a > 161 and g > 107 and r < 150):
                c[:] = rgb("35343a" if heavy else "9b8976")
            if len(p) <= 6 and np.max(np.ptp(p, axis=0)) < 0.217 and (r > 187 or g > 145):
                c[:] = rgb("75542f" if heavy else "ac8e43")
            if (g > r * 1.172 and a < g * 0.575 and np.ptp(p) < 10) or (r > 192 and g < 119 and a < 133):
                c[:] = rgb("795636" if heavy else "aa8037")
    character(b, key, heavy)


class MissingCourses(Sweep):
    """Some rafters and laths bridge the breach. Others have snapped.
    The two gable walls and the timber ring still support both verges."""

    def __init__(self, b, spec, heavy):
        self.across_road = b.style == "cross"
        super().__init__(b.profile, b.w if self.across_road else b.d, b.tiles)
        self.spec = spec
        self.front = -1 if self.across_road else spec.side
        self.heavy = heavy
        self.bays = max(5, round(self.tip * 2 / 1.119))
        self.z = np.linspace(-self.tip, self.tip, self.bays + 1)

    def point(self, s, j, z):
        p = super().point(s, j, z)
        if self.heavy:
            p[1] -= 0.136 * (j / self.rows) ** 2 * (1 - (z / self.half) ** 2)
        return p

    def lost(self, s, i, j):
        if i not in range(self.bays) or j not in range(self.rows):
            return False
        front = s == self.front
        seed = self.spec.seed
        a = round((self.bays - 1) * (0.575 if seed % 2 else 0.419))
        u = i - a
        v = j - round(self.rows * (0.61 if seed % 3 else 0.452))
        if not self.heavy:
            return front and ((u == 0 and v in (0, -1)) or (u == -1 and v == 0 and seed % 2))
        if not front:
            return False
        return (
            (abs(u) + abs(v) * 0.742 < 2.33 and j < self.rows - 1)
            or (u == 1 and j in (0, 1, 2))
            or (u == -1 and v == 2 and j < self.rows - 1)
        )

    def crown(self, m):
        super().crown(m)
        if not self.heavy:
            return
        # Close the loft. The outer gable only faces the street.
        x = self.across - 0.417
        y = self.profile[0][1] - 0.232
        m.plane(V(0, y, 0), x * 2, self.run, "392726", Y)
        for s in BOTH:
            m.plane(V(x * s, y + 0.264, 0), self.run, 0.528, "57382b", -X * s)
        for e in BOTH:
            z = e * (self.run * 0.5 - 0.045)
            for s in BOTH:
                last = V(x * s, self.profile[0][1] - 0.049, z)
                for j, (half, _) in enumerate(self.profile):
                    if half >= x:
                        continue
                    p = self.point(s, j, z) - Y * 0.096
                    m.face([last, p, V(p[0], y, z), V(last[0], y, z)], "54392e", -Z * e)
                    last = p

    def slope(self, m, s):
        for t in BOTH:
            self.verge(m, s, t)
        for i, (z, w) in enumerate(pairwise(self.z)):
            for j in range(self.rows):
                p = [self.point(s, j + k, u) for k, u in ((0, z), (0, w), (1, w), (1, z))]
                a, b, c, d = p
                top = [a + 0.013 * Y, b + 0.013 * Y, c - 0.042 * Y, d - 0.042 * Y]
                low = [q - Y * 0.199 for q in p]
                if self.lost(s, i, j):
                    if not self.heavy:
                        fold(m, low, DARK, Y)
                        for f in (0.09, 0.387, 0.697):
                            m.beam(mix(a, d, f) - Y * 0.139, mix(b, c, f) - Y * 0.139, 0.051, 0.117, CUT, Y)
                    elif s == self.front and j == 1 and i < self.bays - 1:
                        m.beam(a - Y * 0.106, mix(a, d, 0.714) - 0.126 * Y, 0.114, 0.104, CUT, Z)
                    continue
                finish.shingle(m, top, self.tiles, i, j, 2)
                # The broken edge shows the depth of its courses.
                down = 0.199 if not j or self.lost(s, i, j - 1) else 0.042
                m.face(
                    [top[0], top[1], b - down * Y, a - down * Y],
                    CUT if down > 0.1 else tint(self.tiles, 0.69),
                    s * X,
                )
                if self.lost(s, i, j + 1):
                    m.face([top[2], top[3], low[3], low[2]], DARK, -s * X)
                for k, r, t in [(0, 3, -1), (1, 2, 1)]:
                    if self.lost(s, i + t, j):
                        m.face([top[k], top[r], low[r], low[k]], CUT, t * Z)
                if j < 2 or self.heavy or i == 0 or i == self.bays - 1:
                    fold(m, low, DARK, -Y)
        for i in (0, 1, -2):
            j = 1 if i == 0 else self.rows - 2
            z = self.z[i] + 0.327
            if self.lost(s, i % len(self.z), j) or self.lost(s, i % len(self.z), j - 1):
                continue
            u = self.point(s, j, z)
            n = unit(np.cross(self.point(s, j + 1, z) - u, Z * s))
            moss(m, u + Y * 0.021, 0.124 if i else 0.161, 13 + i, n)
        if self.heavy:
            for i, z in enumerate(self.z[1:-1]):
                # Cross the empty loft on whole and snapped common rafters.
                limit = round(self.rows * (0.498 if i % 3 == 1 else 1))
                p = self.point(s, 0, z) - Y * 0.224
                q = self.point(s, limit, z) - Y * 0.232 + X * s * 0.083
                m.beam(p, q, 0.145, 0.181, "604132", Z)
                if limit != self.rows:
                    m.beam(q, q + V(-s * 0.217, 0.122, 0.103), 0.077, 0.079, "9e7243", Z)
            for j in (2, self.rows - 2):
                p = self.point(s, j, self.z[0]) - Y * 0.273
                q = self.point(s, j, self.z[-1]) - Y * 0.273
                m.beam(p, q, 0.117, 0.099, "79513c", Y)
        else:
            for z in self.z[1:-1]:
                m.beam(
                    self.point(s, 0, z) - Y * 0.215, self.point(s, 2, z) - Y * 0.214, 0.128, 0.124, OAK, Z
                )


def old_hip(m, hip, spec, heavy):
    # Take out a single run of laths, always off centre. The reverse slope
    # remains largely whole, so there is a dark attic behind the breach.
    main = 1 + spec.side if spec.seed in (29, 88) else 3
    missing = set()

    def lost(k, i, j, n, pts):
        center = max(1, n // 2 - (spec.seed % 2))
        x = i - center
        y = j - (2 + spec.seed % 3)
        if not heavy:
            gone = k == main and x == 0 and y in (-1, 0)
        elif k == main:
            gone = (x == 0 and -3 <= y <= 1) or (x == -1 and y in (-1, 0, 1)) or (x == 1 and y in (-1, -2))
        elif k in (3, 1 + spec.side):
            gone = (x == 0 and y in (-1, 0)) or (x == 1 and y == 0)
        else:
            gone = k == (main + 1) % 4 and x == 0 and y == -1
        if not gone or j >= hip.rows - 1:
            return False
        missing.add((k, i, j, n))
        if not heavy:
            fold(m, [q - 0.089 * Y for q in pts], DARK, Y)
        return True

    hip.draw(m, lost)
    # Dark loft boards under the common rafters follow the hips. Carry the
    # boards right down to the wall plate, including the bend of a mansard.
    rows = sorted({0, round(hip.rows * hip.knee), hip.rows})
    for i, j in pairwise(rows):
        a, b = hip.rim(i), hip.rim(j)
        depth = 0.273 if heavy else 0.154
        for k in range(4):
            p = [q - Y * depth for q in [a[k - 1], a[k], b[k], b[k - 1]]]
            m.face(p[:3] if np.linalg.norm(p[2] - p[3]) < 0.001 else p, "372b27", Y)
    for k, i, j, n in sorted(missing):
        a, b, c, d = [hip.point(k, q, u / n) for q, u in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))]
        for u, v, du, dv in [(a, b, 0, -1), (b, c, 1, 0), (c, d, 0, 1), (d, a, -1, 0)]:
            if (k, i + du, j + dv, n) in missing:
                continue
            inward = unit((a + b + c + d - 2 * (u + v)) * V(1, 0, 1))
            edge = Y * (0.141 + 0.003 * (i + j))
            m.face([u, v, v - edge + inward * 0.014, u - edge + inward * 0.014], "714631", inward)
        if (i + j) % 3 or not heavy:
            for t in (0.49,) if heavy else (0.284, 0.652):
                m.beam(mix(a, d, t) - Y * 0.047, mix(b, c, t) - Y * 0.047, 0.051, 0.109, "895540", Y)
    if heavy:
        for k in sorted({r[0] for r in missing}):
            for t in (0.28, 0.5, 0.731):
                p = hip.point(k, 0, t) - Y * 0.146
                j = round(hip.rows * hip.knee)
                q = hip.point(k, j, t) - Y * 0.139
                r = hip.point(k, hip.rows, t) - Y * 0.149
                if j:
                    m.beam(p, q, 0.147, 0.124, "845335", Y)
                m.beam(q, mix(q, r, 0.72 if t == 0.5 else 0.924), 0.167, 0.137, "755031", Y)
    for k in (3, 1 + spec.side):
        for j in (1, hip.rows - 2):
            t = 0.167 if j == 1 else 0.848
            pt = hip.point(k, j, t)
            normal = unit(np.cross(hip.point(k, j + 1, t) - pt, hip.point(k, j, t + 0.03) - pt))
            if normal[1] < 0:
                normal = -normal
            moss(m, pt + Y * 0.043, 0.153 if j == 1 else 0.11, 29 + j + k, normal)


def open_roof(b, spec, heavy):
    tail = b.m.faces[b.shell_end :]
    old = Mesh()
    if b.hip:
        old.box((0, b.h / 2, 0), (b.w, b.h, b.d), b.wall_color, skip="y")
        old_hip(old, b.hip, spec, heavy)
    else:
        roof = MissingCourses(b, spec, heavy)
        finish.pitched(old, b.w, b.d, b.profile, b.tiles, b.wall_color, b.style == "cross", 0.03, roof=roof)
    old.faces.extend(tail)
    b.m = old


def build(key, state):
    spec = PLANS[key]
    b = spec.draw(plan=state)
    if state == "ruined":
        from town_ruins import collapse

        return collapse(key, spec, b)
    if state == "overgrown":
        from town_vines import takeover

        return takeover(key, spec, b)
    heavy = state == "derelict"
    open_roof(b, spec, heavy)
    age_signs(b, key, heavy)
    defects(b, key, spec, state)
    m = finish.finish(b.finish())
    return wash(m, 0.457 if heavy else 0.242)


# Alternate descriptions and camera angles belong to each state.
# The intact building keeps its original description and thumbnail view.
VIEWS = {
    "post-office": {"ruined": [36, 22]},
    "grocery": {"ruined": [40, 25]},
    "engine-shed": {"ruined": [42, 24], "derelict": [37, 23]},
    "garden-bungalow": {"ruined": [-36, 23]},
    "signal-box": {"ruined": [-33, 21], "derelict": [-32, 25], "neglected": [-32, 23]},
    "bookshop": {"ruined": [-38, 21]},
    "florist": {"ruined": [-32, 24]},
    "apartments": {"ruined": [37, 21], "derelict": [30, 21]},
    "villa": {"ruined": [35, 22], "derelict": [32, 21]},
    "wheelwright": {"ruined": [41, 21]},
}
DESCRIPTIONS = {
    "post-office": [
        "One crimson shutter hangs by its top hinge. A plank covers the other window and the pillar box leans towards the road.",
        "Broken rafters show through the slate roof. Crossed planks seal the door beneath the envelope sign.",
        "The envelope sign survives on half a gable. An open door and the tilted pillar box stand beside the exposed sorting room.",
        "Red flowers frame the door. A vine crosses the slate ridge and reaches down towards the pillar box.",
    ],
    "grocery": [
        "The fruit bins are gone. A striped awning with a torn hem hangs below the loose upstairs shutter.",
        "The display is boarded over and the rafters show through a wide break in the clay tiles.",
        "One end of the awning has fallen into the empty stall. The apple sign rests against the boards below an exposed upstairs floor.",
    ],
    "engine-shed": [
        "The big doors are streaked and the arched side windows have cracked. A bare patch interrupts the slate beside the roof vent.",
        "Cross braces bar the engine doors. Several roof courses and most of the glazing are gone.",
        "One gate hangs open onto the tracks. A strip of roof and a row of tall brick arches remain over the shed floor.",
        "Ivy spills through the eaves above the fanlight. Tall grass grows between the rails.",
    ],
    "garden-bungalow": [
        "Tiles have slipped above the veranda and weeds are taking hold at the edge of the porch.",
        "Splintered battens cover the windows behind the porch rail. The roof has opened up on two sides.",
        "A brick chimney rises above the broken walls. Half the veranda stands beside a fallen beam and a row of weeds.",
        "Climbing roses fill the veranda roof, hang between the posts and spread up the green tiles.",
    ],
    "signal-box": [
        "The semaphore droops over the landing. Missing tiles and a cracked pane interrupt the long upper room.",
        "The signal arm has dropped further and the upper room is boarded shut under a broken roof.",
        "The stairs lead to what remains of the operating floor. The arm hangs almost straight down over the railing.",
        "Ivy climbs the signal pole, wraps the handrail and spills over the windows of the upper room.",
    ],
    "bookshop": [
        "The hanging book sign is askew. The shelves are bare and an upstairs shutter has pulled loose.",
        "The book sign hangs at an angle. The dark display window and a broken roof reveal the abandoned shop.",
        "The sign still hangs from its iron arm beside the open doorway. The empty shelves face a torn upper floor.",
        "Violet blossoms trail from the gable, curl around the book sign and hang across the display.",
    ],
    "florist": [
        "A strip of pink canvas is missing. The plants on the front benches have gone to seed.",
        "The bench pots have dried out. The torn blind shades a boarded window below the exposed rafters.",
        "The daisy sign has come down beside the last pots. A piece of green roof still covers the side wall.",
        "A pink flowering vine has climbed out over the striped blind and up the green roof.",
    ],
    "apartments": [
        "A shutter has slipped below the balconies. Cracked panes and weeds mark the corner entrance.",
        "The windows are dark behind broken glass and nailed boards. Rafters show through the mansard.",
        "Two balconies cling to the narrow front wall. Broken floorboards jut out above the rubble on the ground floor.",
    ],
    "villa": [
        "The loose upstairs shutter and missing tiles break the symmetry of the two bay windows.",
        "Planks cover the two bays and the red door. A torn hip roof exposes the timbers around the chimneys.",
        "One bay and a tall brick flue remain beside the open rooms. A broken porch brace leans across the doorway.",
        "Pale flowers spread around the bays. A thick vine runs from the garden corner to the roof ridge.",
    ],
    "wheelwright": [
        "The gable wheel has slipped out of true. The plaster is cracking and some tiles are missing.",
        "The wheel sign sits crooked above the boarded cart doors. A split roof exposes the frame beside the shelter.",
        "The gable wheel has fallen against the wall. Open timber trusses and a single chimney stand over the ruined workshop.",
    ],
}

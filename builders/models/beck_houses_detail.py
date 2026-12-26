"""Joinery, masonry and glass for the Beckford streets. Local wall fronts face +Z."""

from functools import lru_cache
from itertools import pairwise
from math import pi
from random import Random

import numpy as np
import town_finish as town
from mesh import Mesh, V, X, Y, Z, rgb, rot, tint, uvbox
from PIL import Image, ImageDraw
from streets import curve
from thimblewick import BOTH, CUT, DARK, OAK, flowerbox, panel

MILK, WHEAT, SAFFRON, INDIGO = "f6e7c9", "ebd2a9", "ebbb63", "495875"
SAGE, EVERGREEN, OLIVE, BLUE = "72a48b", "195648", "607d5b", "1c505f"
PITCH, COAL, SANDSTONE, IVORY = "443431", "383135", "d9b495", "f1dab3"
GILT, BRASS, TERRA, SLATE = "f6c46b", "c38544", "ba5531", "626372"
BRICK, FLINT = "b76146", "aea397"
GOLD, SCARLET, PLUM, CIDER = "ffcf79", "bd4634", "79333a", "ca8245"
PAINT = [MILK, WHEAT, SAFFRON, INDIGO, SAGE, IVORY, BRICK, FLINT]


class StreetSheet:
    """Town shingle, oak and stone patterns, plus leaded glass and two wall finishes."""

    compact = True

    def __init__(self, far):
        self.far = far

    def image(self):
        return self.draw(self.far)

    @staticmethod
    @lru_cache(maxsize=2)
    def draw(far):
        rng = Random(77)
        im = Image.new("RGB", (512, 512), "white")
        im.paste(town.TownSheet.image().convert("RGB"))
        pen = ImageDraw.Draw(im)
        for x0, w in ((260, 75), (344, 74), (426, 80)):
            for y in range(122):
                t = y / 122
                color = (int(238 + 17 * t), int(159 + 54 * t), int(77 + 34 * t))
                pen.line((x0, y, x0 + w, y), color)
            # A soft, irregular slash of daylight on the upper panes.
            pen.polygon([(x0 + 5, 0), (x0 + 12, 0), (x0 + w - 10, 79), (x0 + w - 21, 74)], "#ffd482")
            pen.line((x0 + 24, 3, x0 + w - 12, 47), "#ffd07f", width=3)
            pen.rectangle((x0, 0, x0 + w, 121), outline="#b26339", width=3)
        # Tilted diamonds, clipped to the lead cames around the casement.
        pane = im.crop((260, 0, 336, 122))
        d = ImageDraw.Draw(pane)
        for k in range(-6, 6):
            for side in BOTH:
                d.line((0, 32 * k, 76, 32 * k + side * 110), "#68402d", 3)
        im.paste(pane, (260, 0))
        for x in (369, 393):
            pen.line((x, 0, x, 121), "#734932", 3)
        for y in (29, 60, 91):
            pen.line((344, y, 418, y), "#734932", 4)

        # Fitted display case. Warm silhouettes of flagons, bound ledgers and bowls.
        for j in range(3):
            y = 243 - j * 34
            pen.rectangle((259, y, 504, y + 6), "#694030")
            pen.rectangle((259, y, 504, y + 1), "#d79452")
            for i in range(6):
                x = 280 + 40 * i
                n = rng.randrange(6)
                c = rng.choice(["#8e4137", "#387777", "#a6643b", "#465c49", "#f5deae"])
                if n <= 2:
                    pen.rounded_rectangle((x - 8, y - 17, x + 8, y - 1), 5, c)
                    pen.rectangle((x - 4, y - 24, x + 4, y - 16), c)
                    pen.rectangle((x - 6, y - 25, x + 6, y - 23), c)
                    pen.line((x - 4, y - 15, x - 5, y - 10), "#e7c593", 2)
                    pen.line((x - 8, y - 6, x + 8, y - 6), "#e5b762", 2)
                elif n == 3:
                    pen.polygon([(x - 13, y - 10), (x + 13, y - 10), (x + 6, y), (x - 4, y)], c)
                    pen.line((x - 14, y - 11, x + 13, y - 11), "#e7d6aa", 3)
                else:
                    for dx, c in zip((-8, 0, 8), ("#3f6158", "#8e4137", "#97623a")):
                        h = rng.randrange(14, 27)
                        pen.rectangle((x + dx - 3, y - h, x + dx + 3, y - 1), c)
                        pen.line((x + dx - 3, y - h + 4, x + dx + 3, y - h + 4), "#e3b268", 2)
        for y in range(128, 255):
            for x in range(256, 512):
                if im.getpixel((x, y)) == (255, 255, 255):
                    im.putpixel((x, y), (236, 153 + int((y % 34) * 1.6), 72))

        # Brick with staggered headers. The flint panel is laid with hand-knapped
        # elongated nodules in a much lighter mortar.
        for x0, base in ((0, 169), (256, 211)):
            pen.rectangle((x0, 256, x0 + 255, 511), (base, base, base))
            for j in range(32):
                y = 256 + 8 * j
                for i in range(-1, 16):
                    x = 16 * i + 8 * (j % 2)
                    val = rng.randrange(203, 251) if not x0 else rng.randrange(134, 220)
                    if x0:
                        outline = [(1, 3), (3, 1), (11, 1), (14, 2), (14, 5), (11, 6), (5, 6), (1, 5)]
                        outline = [(u + rng.randint(-1, 1), v + rng.randint(0, 1)) for u, v in outline]
                    else:
                        outline = [(0, 2), (1, 1), (13, 1), (14, 1), (14, 6), (13, 7), (0, 7)]
                    pts = [(x0 + max(0, min(255, x + u)), y + v) for u, v in outline]
                    pen.polygon(pts, (val,) * 3)
                    pen.line(pts[:3], (min(255, val + 22),) * 3)
                    pen.line(pts[4:7], (val - 29,) * 3)
                    if x0:
                        pen.line(pts[:2] + [pts[-2]], (val - 21,) * 3)
        if far:
            im = im.resize((256, 256), Image.Resampling.LANCZOS)
        return im.quantize(colors=116, dither=Image.Dither.NONE)


def finish(m, far):
    # Map the grain and ashlar before the common finish adds its timber stains.
    # Use the same world-space UV origin across the gable strips.
    for p, c, uv, _, n, _ in m.faces:
        if (uv != 6).any() or abs(n[1]) > 0.95:
            continue
        paint = next((col for col in PAINT if np.array_equal(c[0], rgb(col))), None)
        if paint in (BRICK, FLINT) and max(np.ptp(p, axis=0)) > 0.2:
            q = p[:, 0 if abs(n[2]) > 0.5 else 2]
            uv[:, 0] = 127.5 + (256 if paint == FLINT else 0) + 42 * q
            uv[:, 1] = 509 - 28 * p[:, 1]
        elif paint:
            uv[:] = town.grain(p, n, False)
        elif np.array_equal(c[0], rgb(PITCH)):
            uv[:] = town.grain(p, n)
    m = town.finish(m)
    m.paint = StreetSheet(far)
    if far:
        for _, _, uv, *_ in m.faces:
            uv *= 0.5
    return m


class CappedRoof(town.Sweep):
    """Close the distant ridge with a single folded cap, retaining its swept profile."""

    def crown(self, m):
        line = []
        for z in (-self.half + 0.027, 0, self.half - 0.027):
            p = self.point(1, self.rows, z)
            if abs(z) > self.tip:
                p[1] = self.profile[-1][1]
            line.append(
                [
                    p + V(x, y, 0)
                    for x, y in (
                        (-0.144, -0.058),
                        (-0.063, 0.124),
                        (0.063, 0.124),
                        (0.144, -0.058),
                        (0, -0.121),
                    )
                ]
            )
        for a, b in pairwise(line):
            for j in range(5):
                k = (j + 1) % 5
                m.face([a[j], a[k], b[k], b[j]], self.tiles, np.cross(Z, a[k] - a[j]))
        m.face(line[0], self.tiles, -Z)
        m.face(line[-1], self.tiles, Z)


def pitched(m, w, d, h, height, wall, tiles, far, *, across=False, bottom=0.06, sweep=0.44):
    """Place the eave relative to the wall plate on either roof axis."""
    span, run = (d, w) if across else (w, d)
    profile = curve(span / 2 + 0.36, h, h + height, 5 if far else max(6, round(span / 0.745)), sweep)
    diff = np.interp(span / 2, *np.array(profile[::-1]).T) - h - 0.123
    profile = [(x, y - diff) for x, y in profile]
    roof = (CappedRoof if far else town.Sweep)(profile, run, tiles)
    town.pitched(m, w, d, profile, tiles, wall, across, bottom, roof)
    # The shared stonecrop clusters sit on one plane. Seat adjacent crowns
    # at different depths so their undersides do not coincide.
    depth = 0
    for i, (p, c, _, _, n, _) in enumerate(m.faces):
        if len(p) == 4 and n[1] < -0.9999 and p[0, 1] > h - 0.54 and c[0, 1] > c[0, 0]:
            for q, *_ in m.faces[i - 4 : i + 1]:
                q[:, 1] -= 0.007 * depth
            depth = (depth + 1) % 4
    return profile[-1][1]


class House:
    """Keep street, right, garden and left elevations in local wall coordinates."""

    def __init__(self, w, d, h, rise, wall, tiles, far, *, across=False, jetty=0, upper=None, timber=OAK):
        self.w, self.d, self.h = w, d, h
        self.j, self.far = jetty, far
        self.body = Mesh(ao=0.19)
        self.front, self.right, self.rear, self.left = self.walls = [Mesh() for _ in range(4)]
        self.top = [Mesh() for _ in range(4)]
        if jetty or upper:
            self.body.box((0, 1.49, 0), (w, 2.92, d), wall, skip="Yy")
        self.peak = pitched(
            self.body,
            w + 2 * jetty,
            d + 2 * jetty,
            h,
            rise,
            upper or wall,
            tiles,
            far,
            across=across,
            bottom=2.93 if jetty or upper else 0.025,
        )
        town.ashlar(self.body, w + 0.12, d + 0.12, 0.30, 0.15, "aa937d")
        self.body.box((0, 0.32, 0), (w + 0.161, 0.107, d + 0.161), timber)
        self.band(2.985, 0.205, timber)
        self.band(h - 0.124, 0.174, timber)
        if not far:
            self.band(h - 0.216, 0.054, tint(timber, 1.2), 0.176)
            self.band(3.086, 0.058, tint(timber, 1.15), 0.151)
        if jetty:
            # Paired piers under the projecting storey. Cut the haunch into
            # each wall plane and end the tenons below the sill beam.
            for i, side in enumerate(self.walls):
                span = d if i % 2 else w
                for k in np.linspace(-span / 2 + 0.16, span / 2 - 0.16, 4 if far else 6):
                    panel(side, k, 2.844, jetty + 0.115, 0.198, 0.134, jetty + 0.149, timber)
                    if abs(k) > span * 0.36 or (not far and abs(k) > span * 0.18):
                        brace = Mesh()
                        town.cut_beam(brace, 0, 2.408, 0.081, 0.394, jetty + 0.041, col=timber, d=0.147)
                        side.put(brace, V(k, 0, 0), rot(-90))
        self.across = across

    def band(self, y, h, col, out=0.126):
        self.body.box((0, y, 0), (self.w + 2 * self.j + out, h, self.d + 2 * self.j + out), col)

    def corners(self, col, *, lower=True, upper=True):
        for a in BOTH:
            for b in BOTH:
                for y, h, j in ((1.61, 2.563, 0), (self.h / 2 + 1.5, self.h - 3, self.j)):
                    if (j == 0 and y < 2 and not lower) or (y > 2 and not upper):
                        continue
                    self.body.box(
                        (a * (self.w / 2 + j - 0.008), y, b * (self.d / 2 + j - 0.008)),
                        (0.207, h, 0.207),
                        col,
                    )

    def chimney(self, x, z, extra=0.635):
        town.stack(self.body, x, z, self.h - 0.31, self.peak + extra, not self.far)
        if self.far:
            for k in BOTH:
                p = V(x + k * 0.192, self.peak + extra, z)
                self.body.cylinder(p - Y * 0.012, p + Y * 0.45, 0.14, TERRA, 5, caps=(False, True))

    def done(self):
        for i, (low, top) in enumerate(zip(self.walls, self.top)):
            r = rot(i * 90)
            p = r @ Z * ((self.w if i % 2 else self.d) / 2)
            self.body.put(low, p, r)
            self.body.put(top, p + r @ Z * self.j, r)
        return finish(self.body, self.far)


def field(a, x, y, z, w, h, col):
    panel(a, x, y, z, w, h, z + 0.025, col)


def sash(a, x, y, w, h, paint, far, *, lead=False, trim=False, shutters=False, flowers=False, bay=False):
    """Set a glazed sash between deep rails, with cast shadows inside the reveal."""
    field(a, x, y, 0.088, w + 0.086, h + 0.09, DARK)
    field(a, x, y, 0.125, w + 0.05, h + 0.05, paint)
    pane = (263, 4, 69, 112) if lead else ((347, 4, 68, 112) if far else (430, 4, 72, 112))
    a.plane(V(x, y, 0.139), w - 0.113, h - 0.126, "ffffff", uv=uvbox(*pane))
    if not far:
        if lead:
            panel(a, x, y, 0.195, 0.082, h - 0.03, 0.071, paint)
        else:
            for k in (-1, 1):
                panel(a, x + k * w * 0.159, y, 0.171, 0.041, h - 0.064, 0.044, paint)
            for k in (-1, 0, 1):
                panel(
                    a,
                    x,
                    y + k * h * 0.229,
                    0.184 if k else 0.204,
                    w - 0.05,
                    0.041 if k else 0.071,
                    0.063 if k else 0.087,
                    paint,
                )
        for k in BOTH:
            panel(a, x + k * (w / 2 - 0.004), y, 0.222, 0.081, h + 0.083, 0.134, paint)
    if trim:
        for k in BOTH:
            panel(a, x + k * (w / 2 + 0.113), y, 0.1, 0.151, h + 0.16, 0.127, SANDSTONE)
    for k in BOTH:
        panel(
            a,
            x,
            y + k * (h / 2 + 0.067),
            0.249 if k < 0 else 0.204,
            w + (0.109 if bay else 0.315),
            0.117,
            0.277,
            SANDSTONE if trim else paint,
        )
    if shutters:
        for k in BOTH:
            u = x + k * (w / 2 + 0.252)
            field(a, u, y, 0.082, 0.326, h - 0.03, shutters)
            for j in BOTH:
                panel(a, u, y + j * h * 0.312, 0.121, 0.345, 0.071, 0.055, tint(shutters, 0.76))
    if flowers:
        flowerbox(a, x, y - h / 2 - 0.335, w, far)


def rainpipe(a, x, h, reach, far, jetty=0, pier=0):
    """A swan-neck from the fascia to the drain at the foot of the wall."""
    offsets = [(0.264, 0.244 + pier), (0.429, 0.146 + pier)]
    if pier:
        offsets.extend([(2.487, 0.146 + pier), (2.926, 0.146)])
    if jetty:
        offsets.extend([(2.484, 0.146), (2.761, 0.161 + jetty)])
    offsets.extend([(h - 0.482, 0.146 + jetty), (h - 0.196, reach), (h + 0.034, reach)])
    pts = [V(x, y, z) for y, z in offsets]
    a.pipe(pts, 0.049, COAL, 5 if far else 7, smooth=False)
    if not far:
        for y in (0.51, 2.217, h - 0.549):
            z = 0.146 + (jetty if y > 2.5 else pier)
            field(a, x, y, z + 0.068, 0.153, 0.092, COAL)
            a.cylinder(V(x, y - 0.052, z), V(x, y + 0.052, z), 0.067, COAL, 7)


def lantern(a, x, height, far, depth=0.55):
    """An amber coach lamp with a folded metal cap and pointed foot."""
    field(a, x, height + 0.146, 0.13, 0.142, 0.46, COAL)
    panel(a, x, height + 0.328, depth + 0.063, 0.071, 0.066, depth + 0.078, COAL)
    if not far:
        a.beam((x, height - 0.02, 0.04), (x, height + 0.331, depth - 0.061), 0.036, 0.042, COAL, X)
    p = V(x, height, depth)
    a.lathe(
        p,
        [(0.037, -0.312), (0.152, -0.212), (0.202, 0.175), (0.24, 0.19), (0.061, 0.309), (0.038, 0.373)],
        4,
        COAL,
        phase=pi / 4,
    )
    for i in range(4):
        b = rot(i * 90)
        face = [
            p + b @ V(s * w, y, z)
            for s, w, y, z in (
                (-1, 0.084, -0.18, 0.115),
                (1, 0.084, -0.18, 0.115),
                (1, 0.116, 0.149, 0.149),
                (-1, 0.116, 0.149, 0.149),
            )
        ]
        a.face(face, ["f69823", "f69823", "ffce6a", "ffce6a"], b @ Z)
    if not far:
        a.cylinder(p + Y * 0.345, p + Y * 0.405, 0.068, BRASS, 6)
        a.cylinder(p - Y * 0.323, p - Y * 0.269, 0.059, BRASS, 6)


def entry(a, x, paint, far, *, w=1.08, trim=OAK, glass=True):
    """Panelled door with brass furniture and a small transom."""
    from streets import threshold

    threshold(a, x, w + 0.112, 0.472)
    field(a, x, 1.314, 0.086, w + 0.235, 2.35, DARK)
    panel(a, x, 1.158, 0.128, w, 2.055, 0.067, paint)
    for k in BOTH:
        panel(a, x + k * (w / 2 + 0.072), 1.317, 0.207, 0.142, 2.365, 0.238, trim)
        if not far:
            panel(a, x + k * (w / 2 + 0.071), 0.347, 0.245, 0.177, 0.38, 0.119, trim)
            panel(a, x + k * (w / 2 + 0.072), 2.36, 0.249, 0.185, 0.189, 0.136, trim)
    panel(a, x, 2.55, 0.285, w + 0.506, 0.173, 0.313, trim)
    panel(a, x, 2.2, 0.194, w + 0.084, 0.084, 0.129, trim)
    a.plane(V(x, 2.337, 0.127), w - 0.011, 0.194, "ffffff", uv=uvbox(265, 23, 65, 16))
    if glass:
        panel(a, x, 1.574, 0.157, w * 0.77, 0.961, 0.036, trim)
        a.plane(V(x, 1.574, 0.164), w * 0.687, 0.877, "ffffff", uv=uvbox(264, 6, 68, 110))
        if not far:
            panel(a, x, 1.574, 0.191, 0.044, 0.918, 0.053, trim)
    if not far:
        for y, h in [(0.645, 0.576)] if glass else [(0.645, 0.576), (1.554, 0.882)]:
            for s in BOTH:
                panel(a, x + s * w * 0.206, y, 0.148, w * 0.329, h, 0.037, tint(paint, 0.57))
                panel(a, x + s * w * 0.206, y, 0.175, w * 0.267, h - 0.075, 0.043, tint(paint, 1.137))
        panel(a, x, 1.021, 0.178, 0.261, 0.045, 0.064, BRASS)
    p = V(x + w * 0.39, 1.043, 0.235)
    a.cylinder(p - Z * 0.117, p, 0.055, GILT, 7)


def windowcase(a, x, w, paint, far, *, stock="pots"):
    """Glazed display case standing proud of the shopfront, with panelled skirting."""
    field(a, x, 1.414, 0.115, w + 0.136, 2.263, DARK)
    panel(a, x, 1.401, 0.189, w + 0.042, 2.132, 0.123, paint)
    panel(a, x, 0.721, 0.334, w + 0.327, 0.132, 0.351, paint)
    panel(a, x, 2.512, 0.308, w + 0.277, 0.218, 0.322, paint)
    panel(a, x, 2.666, 0.358, w + 0.381, 0.113, 0.38, CUT)
    for side in BOTH:
        panel(a, x + side * w * 0.504, 1.442, 0.281, 0.139, 2.261, 0.208, paint)
    pane = (262, 145, 239, 102) if stock == "pots" else (428, 13, 73, 102)
    a.plane(V(x, 1.498, 0.208), w - 0.117, 1.459, "ffffff", uv=uvbox(*pane))
    a.plane(V(x, 2.318, 0.209), w - 0.123, 0.171, "ffffff", uv=uvbox(266, 23, 61, 20))
    n = max(2, round(w / 0.732))
    for u in np.linspace(x - w / 2, x + w / 2, n + 1)[1:-1]:
        panel(a, u, 1.584, 0.264, 0.067, 1.663, 0.098, paint)
    panel(a, x, 2.216, 0.274, w - 0.051, 0.062, 0.127, paint)
    if not far:
        panel(a, x, 2.574, 0.323, w + 0.159, 0.023, 0.031, GILT)
        for i in range(n):
            u = x + w * ((i + 0.5) / n - 0.5)
            panel(a, u, 0.526, 0.221, w / n - 0.106, 0.167, 0.054, tint(paint, 0.724))
        if stock == "vases":
            from streets import pot

            for i in range(n):
                u = x + w * ((i + 0.5) / n - 0.5)
                pot(a, V(u, 0.781, 0.278), (0.331, 0.421)[i % 2], 0.103, (INDIGO, PLUM)[i % 2], False)

    if stock == "books":
        # Book spines stack in different widths at the front of each shelf.
        for i in range(3):
            y = 0.794 + i * 0.431
            panel(a, x, y, 0.236, w - 0.141, 0.054, 0.059, CUT)
            for j in range(n * 4):
                k = (i + j * 11) % 7
                h = 0.214 + 0.019 * k
                dx = (w - 0.193) / (n * 4)
                u = x + (w - 0.193) * ((j + 0.5) / (n * 4) - 0.5)
                col = [PLUM, OLIVE, BLUE, BRICK, DARK, CUT, EVERGREEN][k]
                panel(a, u, y + h * 0.5 + 0.023, 0.229, dx - 0.011, h, 0.036, col)
                if not far:
                    a.plane(V(u, y + h * 0.73, 0.237), dx - 0.028, 0.033, GILT)
    if stock == "tailor":
        # A rail of waistcoats on brass hangers with a gilt line of buttons.
        panel(a, x, 1.956, 0.271, w - 0.081, 0.051, 0.098, CUT)
        for j in range(n):
            u = x + w * ((j + 0.5) / n - 0.5)
            col = (EVERGREEN, PLUM, BLUE)[j % 3]
            panel(a, u, 1.868, 0.263, 0.036, 0.163, 0.041, BRASS)
            a.face([V(u + dx, y, 0.241) for dx, y in ((-0.239, 1.67), (0, 1.858), (0.239, 1.67))], CUT, Z)
            a.face(
                [
                    V(u + dx, y, 0.25)
                    for dx, y in (
                        (-0.235, 1.706),
                        (-0.131, 1.792),
                        (0.131, 1.792),
                        (0.235, 1.706),
                        (0.181, 1.076),
                        (-0.181, 1.076),
                    )
                ],
                col,
                Z,
            )
            a.face(
                [V(u + dx, y, 0.257) for dx, y in ((-0.088, 1.783), (0, 1.472), (0.088, 1.783))], IVORY, Z
            )
            if not far:
                for y in (1.38, 1.254, 1.126):
                    a.plane(V(u, y, 0.258), 0.042, 0.048, GILT)


def hanging_sign(a, x, height, far, mark, ground):
    """A hand-painted trade device in a metal hoop on a curled wrought-iron arm."""
    field(a, x, height - 0.044, 0.115, 0.133, 0.665, COAL)
    panel(a, x, height, 1.142 if not far else 1.16, 0.056, 0.062, 1.192, COAL)
    if not far:
        scroll = [
            (0, -0.25),
            (0.269, -0.24),
            (0.409, -0.147),
            (0.49, 0),
            (0.591, 0.088),
            (0.7, 0.124),
            (0.798, 0.084),
            (0.836, 0),
            (0.838, -0.044),
        ]
        a.pipe([V(x, height + u, z) for z, u in scroll], 0.019, COAL, 4, smooth=False)
        a.cylinder(V(x, height, 1.066), V(x, height, 1.16), 0.054, BRASS, 6)
    p = V(x, height - 0.513, 0.686)
    for s in BOTH:
        a.box(p + V(0, 0.408, 0.183 * s), (0.028, 0.212, 0.038), COAL)
    a.cylinder(p - X * 0.063, p + X * 0.063, 0.39, CUT, 12)
    for s in BOTH:
        face = Mesh()
        face.cylinder(-Z * 0.012, Z * 0.021, 0.362, GILT, 12, caps=(False, True))
        face.cylinder(Z * 0.015, Z * 0.036, 0.321, ground, 12, caps=(False, True))
        if mark == "quill":
            for z, u, v in [
                (0.049, (-0.16, -0.19), (0.147, 0.179)),
                (0.057, (-0.09, -0.052), (0.07, 0.195)),
                (0.066, (0.006, 0.061), (0.172, 0.093)),
            ]:
                face.beam((*u, z), (*v, z), 0.044, 0.061, GILT, Z)
            face.face(
                [
                    V(u, v, 0.108)
                    for u, v in [(-0.067, -0.07), (0.112, -0.004), (0.169, 0.19), (0.018, 0.144)]
                ],
                GILT,
                Z,
            )
        elif mark == "jug":
            face.lathe(
                V(0, -0.204, 0.023),
                [(0.116, 0), (0.159, 0.143), (0.147, 0.199), (0.051, 0.291), (0.073, 0.36)],
                8,
                GILT,
            )
            if not far:
                face.pipe(
                    [
                        V(u, v, 0.062)
                        for u, v in [
                            (0.028, 0.125),
                            (0.15, 0.158),
                            (0.196, 0.137),
                            (0.212, 0.066),
                            (0.122, -0.044),
                        ]
                    ],
                    0.022,
                    GILT,
                    4,
                )
        elif mark == "shears":
            for k in BOTH:
                depth = 0.059 + 0.006 * k
                face.beam((-0.105 * k, -0.133, depth), (0.142 * k, 0.207, depth), 0.034, 0.032, GILT, Z)
                ctr = V(0.111 * k, -0.133, 0.077)
                face.cylinder(ctr - Z * 0.047, ctr, 0.079, GILT, 8)
                face.cylinder(ctr - Z * 0.021, ctr + Z * 0.013, 0.04, ground, 7)
        else:
            for k in BOTH:
                face.beam((k * 0.033, 0.03, 0.054), (k * 0.181, 0.159, 0.054), 0.074, 0.054, GILT, Z)
            face.cylinder(-Z * 0.02, Z * 0.081, 0.132, GILT, 8)
        a.put(face, p + X * 0.064 * s, rot(90 * s))


def hood(m, x, z, y, w, far, paint, wall, *, top=SLATE, extent=2.52):
    """Dormer with returned cheeks that embed into the main slope."""
    local = Mesh()
    h = w * 0.725
    peak = w * 0.37
    local.box((0, h * 0.275, -extent / 2), (w, h * 1.45, extent), wall, skip="Z")
    # Front and cheeks close the gable under the folded cap. Narrow tiles
    # advance from its edges to the ridge, with a strip of flashing behind.
    local.face(
        [
            V(u, v, 0)
            for u, v in [
                (-w / 2, -0.45 * h),
                (-w / 2, h - 0.064),
                (0, h + peak - 0.064),
                (w / 2, h - 0.064),
                (w / 2, -0.45 * h),
            ]
        ],
        wall,
        Z,
    )
    for side in BOTH:
        overhang = w * 0.565

        def pitch(t, side=side, overhang=overhang):
            return V(side * overhang * (1 - t), h - 0.042 + (peak + 0.042) * t, 0.162)

        steps = 2 if far else 3
        for i in range(steps):
            p, q = pitch(i / steps), pitch((i + 1) / steps)
            back = Z * (extent + 0.162)
            roof = [p, p - back, q - back - Y * 0.03, q - Y * 0.03]
            town.shingle(local, roof, town.glaze(top), 0, i, 4)
            local.face([p, p - back, p - back - Y * 0.12, p - Y * 0.12], CUT, side * X)
            local.face([p - Y * 0.12, p - back - Y * 0.12, q - back - Y * 0.12, q - Y * 0.12], OAK, -Y)
        local.beam(pitch(0) - Y * 0.061, pitch(1) - Y * 0.061, 0.142 + 0.012 * side, 0.127, paint, Z)
        panel(local, side * (w / 2 - 0.115), h * 0.442, 0.115, 0.119, h - 0.073, 0.133, paint)
    local.beam(V(0, h + peak - 0.029, 0.199), V(0, h + peak - 0.029, -extent), 0.126, 0.114, top)
    sash(local, 0, h * 0.442, w * 0.651, h * 0.866, paint, far)
    panel(local, 0, h * 0.914, 0.183, w - 0.098, 0.095, 0.203, paint)
    m.put(local, V(x, y, z))

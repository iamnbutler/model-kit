"""One exterior painter's sheet shared by a street of small houses.
Six panels occupy 160 by 164 texels each. In world units the vertical
rule is a 2.928 m storey. Keep five texels of travel beyond every join.
The bottom strip holds six staggered courses of fired clay. CC0."""

from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 4
COLS = (6, 176, 346)
ROWS = (6, 180)
W = 160
H = 164
WHITE = (493, 497)
ROOF = (6, 356, 448, 150)
PLINTH = (465, 355, 40, 117)
# Indices of masonry, with a registered route through each reveal.
GATE, SEA, PORTHOLE, LOFT, PALE, SAGE = range(6)


def sheet(i):
    return COLS[i % 3], ROWS[i // 3]


def tone(k, a=1.0):
    if isinstance(k, str):
        k = bytes.fromhex(k)
    return tuple(max(0, min(255, round(c * a))) for c in k)


class Pencil:
    def __init__(self, w=W, h=H):
        self.canvas = Image.new("RGB", (S * w, S * h), "#e6d2b1")
        self.pen = ImageDraw.Draw(self.canvas)

    def box(self, x, y, u, v, c):
        self.pen.rectangle((round(x * S), round(y * S), round(u * S) - 1, round(v * S) - 1), tone(c))

    def line(self, pts, c, t=0.66):
        self.pen.line([(round(x * S), round(y * S)) for x, y in pts], tone(c), max(1, round(t * S)), joint="curve")

    def poly(self, pts, c):
        self.pen.polygon([(round(x * S), round(y * S)) for x, y in pts], tone(c))

    def oval(self, x, y, a, b, c):
        self.pen.ellipse(((x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S), tone(c))

    def lit(self, x, y, u, v, c, a=1.12, b=0.78, t=1.0):
        self.box(x, y, u, v, c)
        self.poly([(x, y), (u, y), (u - t, y + t), (x + t, y + t), (x + t, v - t), (x, v)], tone(c, a))
        self.poly([(u, y), (u, v), (x, v), (x + t, v - t), (u - t, v - t), (u - t, y + t)], tone(c, b))

    def arc(self, x, y, lo, hi, a, b, c):
        n = max(5, int((b - a) * hi * 0.48))
        pts = [
            (x + r * cos(t), y + r * sin(t)) for r, A, B in [(hi, a, b), (lo, b, a)] for t in np.linspace(A, B, n)
        ]
        self.poly(pts, c)

    def dry(self):
        return self.canvas.resize(tuple(x // S for x in self.canvas.size), Image.Resampling.LANCZOS)


class Facade(Pencil):
    def __init__(self, i):
        super().__init__()
        self.i = i
        self.r = np.random.default_rng(16228 + 37 * i)
        self.box(0, 0, W, H, "f3d4a4")

    def shadow(self, pts, shade=(0.53, 0.48, 0.45), blur=1.92, dx=1.1, dy=2.85):
        im = Image.new("L", self.canvas.size, 0)
        q = [((x + dx) * S, (y + dy) * S) for x, y in pts]
        ImageDraw.Draw(im).polygon(q, 255)
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur * S)), float) / 255.0
        f = np.asarray(self.canvas)
        result = np.uint8(np.clip(f * (1.0 - a[:, :, None] * (1.0 - np.asarray(shade))), 0.0, 255.0))
        self.canvas = Image.fromarray(result)
        self.pen = ImageDraw.Draw(self.canvas)

    def panel(self, x, y, w, h, c):
        self.lit(x, y, x + w, y + h, tone(c, 0.79), 0.67, 1.17, 1.5)
        self.lit(x + 2, y + 2, x + w - 2, y + h - 2, c, 1.22, 0.73, 1.2)

    def entrance(self):
        x, y = 80.0, 69.0
        self.shadow(
            [(42, 162), (42, 69), (50, 46), (63, 35), (95, 34), (112, 48), (118, 69), (118, 162)],
            blur=2.86,
            dx=1.85,
            dy=3.04,
        )
        self.arc(x, y, 22, 38, pi, 2 * pi, "5c4834")
        for j in range(13):
            lo, hi = pi + j * pi / 13.0, pi + (j + 1) * pi / 13.0
            c = tone("ebc590", self.r.uniform(0.922, 1.075))
            ext = 41 if j == 6 else 37.75
            self.arc(x, y, 26.0, ext, lo + 0.013, hi - 0.013, c)
            self.arc(x, y, ext - 1.25, ext, lo + 0.019, hi - 0.019, tone(c, 1.13))
        self.oval(x, y, 28.4, 28.4, "4b362a")
        self.oval(x, y, 26.56, 26.56, "39271c")
        self.oval(x, y, 24.33, 24.33, "7d452a")
        self.oval(x, y, 22.4, 22.4, "ffd47b")
        self.arc(x, y, 0.01, 21.0, pi * 1.064, pi * 1.71, "ffe995")
        for j in range(1, 8):
            t = pi * (1.0 + j / 8)
            self.line([(x, y), (x + 22.9 * cos(t), y + 22.9 * sin(t))], "723626", 1.24)
        self.oval(x, y, 6.6, 6.6, "dd932c")
        self.box(42, y, 118, 164, "624938")
        for j in range(6):
            for a in (42.4, 106.2):
                self.lit(
                    a,
                    y + j * 15.5,
                    a + 11.4,
                    y + j * 15.5 + 15.3,
                    tone("f6d49f", self.r.uniform(0.941, 1.059)),
                    1.133,
                    0.81,
                    0.8,
                )
        self.box(53.6, y, 106.4, 161, "3a281d")
        self.lit(56, 69, 104, 159, "704426")
        self.lit(58.5, 74, 101.5, 159, "985137")
        for a in (62.0, 82.0):
            self.panel(a, 78, 16.0, 41.0, "87402a")
            self.panel(a, 126, 16.0, 27.0, "8d442b")
        self.lit(53.0, 66.0, 107.0, 71.0, "8e613b", 1.29, 0.66, 1.3)
        self.lit(59.2, 157, 101.0, 160, "483421")
        self.lit(41.0, 160.0, 119.0, 164.0, "c8ac8a", 1.13, 0.69, 0.93)
        for s in (-1.0, 1.0):
            a = 80.0 + 32.34 * s
            self.lit(a - 7.2, 64.6, a + 7.2, 69.1, "c4ab89")
            self.lit(a - 6.3, 69.1, a + 6.3, 71.3, "ad8c71")
        self.oval(94.0, 119.0, 3.8, 3.8, "39241d")
        self.oval(94.0, 118.0, 2.92, 2.92, "c3893d")
        self.oval(94.0, 118.0, 1.69, 1.69, "411f1a")
        self.oval(93.2, 116.2, 0.79, 0.82, "fdd397")
        self.lit(91.5, 122.0, 96.5, 124.2, "cd9141")

    def shutter(self, x, a, b, c, w=28.0, slats=12):
        self.box(x - 0.52, a - 0.34, x + w + 0.52, b + 0.56, "302e25")
        self.lit(x, a, x + w, b, c, 1.19, 0.61, 1.5)
        s = (b - a - 8.0) / slats
        for j in range(slats):
            light = (0.94, 1.06, 0.99, 1)[j % 4]
            p = a + 4.0 + s * j
            self.box(x + 3.1, p, x + w - 3.2, p + s, tone(c, 0.60 * light))
            self.box(x + 3.4, p + 1.0, x + w - 3.55, p + s - 0.21, tone(c, light))
            self.line([(x + 3.5, p + 0.86 * s), (x + w - 3.8, p + 0.86 * s)], tone(c, 1.18), 0.67)
        self.lit(x + 0.9, (a + b) * 0.5 - 1.7, x + w - 0.9, (a + b) * 0.5 + 1.7, tone(c, 1.04))
        for h in (a + 6.0, b - 6.0):
            self.box(x + 0.5, h, x + 6.62, h + 2.0, "263228")
            self.oval(x + 5.17, h + 0.88, 0.63, 0.64, "9a7d58")

    def lights(self, a, b, sections, timber):
        self.box(51.0, a, 109.0, b, "332821")
        self.lit(54.0, a + 4.0, 106.0, b - 2.0, timber)
        h = (b - a - 12.0) / sections
        for j in range(sections):
            p = a + 10.0 + h * j
            y1 = p + h - 3.1
            for x in (58.0, 82.0):
                # Three strokes for a lit pane, a warm top shadow and a glint.
                c = tone("ffdc84", 1.04 - 0.031 * j)
                self.box(x - 1, p - 1, x + 21, y1 + 1, tone(timber, 0.72))
                self.box(x, p, x + 20.0, y1, c)
                self.box(x, p, x + 20.0, p + 1.9, "d99346")
                self.poly([(x + 1, p + 2.0), (x + 8, p + 2.0), (x + 1, p + 9.0)], "fff2b0")
        self.lit(78.0, a + 5.0, 82.0, b - 1.0, tone(timber, 1.2))

    def window(self, kind):
        closed = kind == SAGE
        loft = kind == LOFT
        a, b = (30.0, 157.0) if loft else ((40.0, 116.0) if closed else (33.0, 118.0))
        for x, y, u, v in [(45.0, a - 4.0, 115.0, b), (39.0, b, 121.0, b + 5.0)]:
            self.shadow([(x, y), (x, v), (u, v), (u, y)], blur=2.65, dx=1.0, dy=4.4)
        self.box(45.0, a, 115.0, b, "9b7e60")
        self.box(49.0, a, 111.0, b, "644d39")
        self.box(51.0, a, 109.0, b, "352a21")
        self.lit(44.0, a - 4.0, 116.0, a + 1.4, "cfb698", 1.21, 0.74)
        self.lit(40.0, b, 120.0, b + 5.0, "d5bc99", 1.126, 0.61)
        if closed:
            for x in (52.0, 80.0):
                self.shutter(x, a + 2.0, b - 1.0, "448065")
        else:
            self.lights(a, b, 5 if loft else 3, "633429" if loft else "653423")
            for x in (19.0, 113.0):
                self.shadow([(x, a + 2), (x, b - 1), (x + 28, b - 1), (x + 28, a + 2)], blur=1.64, dx=1.61, dy=3.1)
                self.shutter(x, a + 2, b - 1, "a43a28" if loft else "18635b", slats=20 if loft else 14)

    def porthole(self):
        x, y = 80.0, 62.0
        self.shadow([(x + 28 * cos(t), y + 28 * sin(t)) for t in np.arange(18) * pi / 9])
        self.oval(x, y, 28, 28, "745840")
        for i in range(12):
            self.arc(
                x,
                y,
                21.0,
                27.8,
                i * pi / 6.0 + 0.014,
                (i + 1) * pi / 6.0 - 0.014,
                tone("d2b994", self.r.uniform(0.86, 1.12)),
            )
        self.oval(x, y, 21.2, 21.2, "523426")
        self.oval(x, y, 18.9, 18.9, "906344")
        self.oval(x, y, 16.4, 16.4, "ffcb75")
        self.arc(x, y, 0.1, 14.7, pi, 2 * pi, "ffe18f")
        self.lit(x - 1.3, y - 17.0, x + 1.3, y + 17.0, "805738", t=0.65)
        self.lit(x - 17.0, y - 1.3, x + 17.0, y + 1.3, "805738", t=0.65)
        self.lit(x - 23.0, y + 24.8, x + 23.0, y + 29.3, "cfb798")

    def blue(self, k):
        # Both fanlights and the three thresholds register on the
        # original arch. The two alternatives share a 160 px slot.
        self.entrance()
        timber = "116962" if k == 1 else "5f5841"
        self.lit(54.0, 69.0, 106.0, 160.0, tone(timber, 0.79), 1.17, 0.6, 1.64)
        self.lit(57.0, 72.0, 103.0, 158.0, timber, 1.19, 0.7, 1.43)
        if k == 1:
            self.panel(60.0, 76.0, 40.0, 59.0, timber)
            self.panel(60.0, 138.0, 40.0, 16.0, timber)
            self.lit(66.0, 123.0, 94.0, 129.0, "be874c")
            self.box(68.0, 124.0, 92.0, 126.0, "512c17")
            self.lit(90.0, 112.0, 95.0, 119.0, "987648")
            self.oval(92.0, 113.0, 3.56, 3.56, "573a22")
            self.oval(92.0, 112.0, 3.0, 3.0, "cd944a")
            self.oval(91.0, 111.0, 0.94, 0.94, "fae8a9")
            self.oval(80.0, 94.0, 9.8, 9.8, "193139")
            self.oval(80.0, 93.0, 9.0, 9.0, "c2985d")
            self.oval(80.0, 93.0, 6.91, 6.91, "ffd888")
            self.line([(80.0, 86.0), (80.0, 100.0)], "986245", 1.64)
            self.line([(73.0, 93.0), (87.0, 93.0)], "986245", 1.64)
        else:
            for j in range(7):
                x = 58.3 + j * 6.2
                self.lit(x, 73.0, x + 6.28, 157.0, tone("b56931", self.r.uniform(0.8, 1.09)), 1.12, 0.62, 0.64)
            for j in range(2):
                y = 82.0 + 64.0 * j
                self.poly(
                    [(58.0, y - 2.0), (79.0, y - 1.0), (82.0, y), (79.0, y + 1.0), (58.0, y + 2.0)], "392822"
                )
                self.oval(80.0, y, 2.34, 2.34, "42332a")
                self.oval(60.0, y, 2.0, 3.3, "2b2524")
                for x in (60.0, 70.0, 80.0):
                    self.oval(x, y, 0.65, 0.65, "d5b673")
            for x, y in [(88.0, 109.0)]:
                self.oval(x, y, 4.46, 4.46, "37322a")
                self.oval(x, y + 5.0, 5.92, 6.1, "372922")
                self.oval(x, y + 5.0, 4.0, 4.0, "876b3e")
                self.oval(x, y, 2.1, 3.3, "6f492a")
            # Lozenge grille set in the crown of the arch.
            self.arc(80.0, 69.0, 0.1, 22.0, pi, 2.0 * pi, "ffd56e")
            for a in (-1.0, 1.0):
                for b in [-28.0, -16.0, -4.0, 8.0, 20.0]:
                    ts = np.linspace(0.0, 22.0, 83)
                    valid = [(80.0 + t * a + b, 69.0 - t) for t in ts if (t * a + b) ** 2 + t * t <= 20.0**2]
                    if len(valid) > 1:
                        self.line(valid, "773a27", 0.94)
        self.lit(54.0, 66.0, 106.0, 71.0, tone(timber, 0.84), 1.36, 0.87, 1.3)
        self.lit(57.0, 157.0, 103.0, 160.0, "322c24")
        self.lit(41.0, 160.0, 119.0, 164.0, "c8ac8a", 1.13, 0.69, 0.93)

    def coat(self, kind=0):
        if kind:
            self.blue(kind)
        elif self.i == GATE:
            self.entrance()
        elif self.i == PORTHOLE:
            self.porthole()
        elif self.i != PALE:
            self.window(self.i)
        return self.dry()


def wallbase():
    p = Pencil(40, 117)
    r = np.random.default_rng(761)
    p.box(0, 0, 40, 117, "897460")
    # 3 stretcher courses. U runs up the wall, V follows its length.
    for j, (a, b) in enumerate([(0, 12), (12, 23), (23, 35)]):
        for y in [-43 + 19 * (j % 2) + 43 * j0 for j0 in range(4)]:
            c = tone("bea384", r.uniform(0.84, 1.11))
            p.lit(a + 0.3, y + 0.5, b - 0.5, y + 42.7, c, 1.1, 0.89, 0.91)
    p.lit(35.0, 0.0, 40.0, 117.0, "cab495", 1.06, 0.8, 0.99)
    return p.dry()


def clay():
    p = Pencil(448, 150)
    pigments = ("c04d2a", "b74029", "b44a29", "d0522a", "bc4c28", "ad4225", "c54d26")
    for row in range(6):
        y = 25 * row
        for j in range(15):
            x = 32 * j - 16 * (row % 2)
            c = pigments[(row * 3 + j * 2 + j // 3) % len(pigments)]
            p.box(x, y, x + 32, y + 25, c)
            p.box(x, y, x + 32, y + 4, tone(c, 0.79))
            p.box(x, y + 22, x + 32, y + 25, tone(c, 1.08))
            p.box(x, y, x + 0.85, y + 25, tone(c, 0.89))
    return p.dry()


@lru_cache(None)
def full():
    root = Image.new("RGB", (512, 512), "#ffffff")

    def add(x, y, patch, margin=5):
        im = np.pad(np.asarray(patch.convert("RGB")), ((margin, margin), (margin, margin), (0, 0)), mode="edge")
        root.paste(Image.fromarray(im), (x - margin, y - margin))

    for i in range(6):
        if i != PALE:
            add(*sheet(i), Facade(i).coat())
    x, y = sheet(PALE)
    for j in range(2):
        panel = Facade(PALE + j).coat(1 + j)
        patch = panel.crop((32, 0, 128, H)).resize((75, H), Image.Resampling.LANCZOS)
        add(x + 85 * j, y, patch)
    add(*ROOF[:2], clay())
    add(*PLINTH[:2], wallbase())
    return root


@lru_cache(None)
def sheet_at(level):
    im = full()
    if level:
        n = [512, 256, 128][level]
        im = im.resize((n, n), Image.Resampling.LANCZOS)
    return im.quantize([238, 158, 94][level], dither=Image.Dither.NONE)

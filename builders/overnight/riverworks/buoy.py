# SPDX-License-Identifier: CC0-1.0
"""Floating harbour bell, with a turned lip, striped wooden float and Fresnel lantern."""
from math import cos, pi, sin, sqrt, tau
from lathe import (X, Y, Z, O, LIGHT, METAL, PAINT, WOOD, Part, add, mul, point, save,
                   tint)

DARK, BLACK, IRON, BLUE = '432338', '162436', '174255', '1d6576'
BROWN, WOODCUT, OAK, HONEY = '773c26', 'a75425', 'd28035', 'ffb858'
SHADOW, BRONZE, GOLD, STRAW, SPARK = '924017', 'c46a16', 'f8ab29', 'ffdb65', 'fff2af'
YOLK, LEMON, CREAM, IVORY = 'ffa514', 'ffdc37', 'ffd78e', 'fff3cd'


def wooden_float(frame):
    frame.turn(O, Y, [(-94, 208), (-86, 267), (-71, 316), (-52, 349), (-19, 365)],
               [BROWN, WOODCUT, OAK, HONEY], 32, WOOD, smooth=.42)
    frame.turn(O, Y, [(-59, 332), (-42, 363), (-29, 368), (-10, 369), (-4, 364)],
               [BLACK, IRON, BLUE, BRONZE, GOLD], 32)
    # The four ivory patches continue over the shoulder of the float onto its deck.
    profile = [(-16, 359), (3, 371), (66, 372), (106, 357), (131, 329),
               (143, 295), (143, 262), (136, 247), (116, 236), (106, 236)]
    rings = [[(r*cos(j*tau/36), y, -r*sin(j*tau/36)) for j in range(36)]
             for y, r in profile]

    def paint(i, j):
        variation = (1.01, .96, 1.025, .98, 1, .95, 1.02)[j % 7]
        col = ([OAK, CREAM, IVORY, IVORY, IVORY, IVORY, CREAM, OAK, BROWN]
               if (j+1) % 9 <= 2 else
               [BRONZE, YOLK, 'ffc426', LEMON, 'ffe056', LEMON, YOLK, BRONZE, BROWN])
        return tint(col[i], variation)

    frame.loft(rings, paint, PAINT, smooth=.46)
    frame.turn(O, Y, [(65, 270), (100, 259), (111, 237)], [BROWN, WOODCUT, BROWN], 32, WOOD)
    # The ends of the nine planks tuck under a brass retaining ring.
    for i in range(-4, 5):
        z = 52*i
        a, b = z-24.5, z+24.5
        ra, rb = sqrt(238**2-a*a), sqrt(238**2-b*b)
        col = ('a44e2c', 'ba6237', 'b96434', 'c36a39', 'b55632')[i % 5]
        frame.tablet([(-ra, 109, a), (ra, 109, a), (rb, 109, b), (-rb, 109, b)],
                     (0, 14, 0), [BROWN, WOODCUT, OAK, col], WOOD, .982)
        for s in (-1, 1):
            x = sqrt(217**2-z*z)*s
            frame.turn((x, 115, z), Y, [(0, 5), (2, 5)], GOLD, 5)
            # Fine tapered grain, mirrored on alternate planks.
            l = .7 * x
            y = 116.55
            offset = z + (9 if i % 2 else -9) * s
            frame.face([(u*s, y, offset+w*s) for u, w in
                        ((-.14*abs(l), 0), (.33*abs(l), 3), (abs(l), 0), (.33*abs(l), -1))],
                       tint(col, .62), WOOD)
    frame.turn(O, Y, [(107, 249), (117, 249), (123, 244), (123, 229), (117, 224), (105, 224)],
               [SHADOW, STRAW, GOLD, STRAW, SHADOW, BROWN], 32, closed=True)


def mooring(frame):
    # A slack grab line runs between four through-bolted ears.
    for j in range(4):
        a = (j+.5)*pi/2
        u = (cos(a), 0, sin(a))
        p = add(mul(u, 353), (0, 67, 0))
        frame.turn(p, u, [(-12, 43), (23, 43), (29, 35), (33, 27)],
                   [BLACK, IRON, BLUE, GOLD], 10)
        frame.turn(p, u, [(31, 20), (51, 20), (56, 26), (65, 26), (69, 20)],
                   [BRONZE, STRAW, GOLD, STRAW, GOLD], 10)
        path = []
        for k in range(9):
            angle = a+k*pi/16
            drop = sin(pi*k/8)
            d, h = 397+15*drop, 67-42*drop
            radial = (cos(angle), 0, sin(angle))
            path.append([point(add(mul(radial, d), (0, h, 0)), radial, Y,
                               11*cos(tau*t/6), 11*sin(tau*t/6)) for t in range(6)])
        frame.loft(path, lambda i,j: [OAK, HONEY, CREAM, CREAM, HONEY, OAK][(j-1)%6], WOOD, smooth=.55)


def arch(frame):
    # Ceramic socks and brass collars anchor the arch through the yellow timber.
    for s in (-1, 1):
        p = (0, 0, 268*s)
        frame.turn(p, Y, [(106, 69), (150, 69), (158, 61), (160, 50), (184, 46),
                          (192, 44), (197, 42), (207, 41), (215, 35)],
                   [BLACK, BLUE, IRON, IVORY, CREAM, BRONZE, GOLD, STRAW, IRON], 10)
        frame.turn(p, Y, [(198, 32), (256, 30), (466, 29)],
                   [IRON, IRON, BLACK], 12, PAINT)
        frame.turn(p, Y, [(433, 30), (439, 34), (469, 34), (476, 28)],
                   [BRONZE, GOLD, STRAW], 10)
        for face in (-1, 1):
            frame.turn((face*47, 173, 268*s), mul(X, face), [(-7, 10), (2, 10), (5, 7)],
                       [BRONZE, GOLD, STRAW], 8)
    sections = []
    for j in range(17):
        a = pi*j/16
        p = (0, 469+185*sin(a), -268*cos(a))
        # Axis tangent at a=0 points up. X cross -Z = Y.
        outward = (0, sin(a), -cos(a))
        sections.append([point(p, X, outward, 29*cos(tau*k/10), 29*sin(tau*k/10))
                         for k in range(10)])
    frame.loft(sections, lambda i, j: BLUE if j in (2, 3, 4) else IRON,
               PAINT, (IRON, IRON), .76)
    for s in (-1, 1):
        frame.turn((0, 643, s*90), (0, -.24, s), [(-12, 29), (-9, 34), (9, 34), (12, 29)],
                   [BRONZE, GOLD, STRAW], 10)
        # Bearing ears straddle the oscillating tongue of the bell.
        frame.tablet([(-33, 644, 46*s), (33, 644, 46*s), (25, 555, 46*s),
                      (-25, 555, 46*s)], (0, 0, 22), [BRONZE, STRAW, GOLD, GOLD], METAL)
        frame.turn((0, 580, 0), mul(Z, s), [(22, 18), (59, 18), (62, 24), (71, 24)],
                   [IRON, BRONZE, GOLD, STRAW], 10)


def beacon(frame, lit):
    frame.turn(O, Y, [(609, 62), (618, 74), (679, 74), (684, 82), (695, 83), (701, 73)],
               [GOLD, IRON, BLACK, GOLD, STRAW, BLUE], 10)
    # The stepped glass is opaque, so both the lens and its silhouette survive at a distance.
    profile = [(698, 59), (706, 65), (720, 70), (725, 62), (739, 70), (744, 62),
               (758, 70), (764, 62), (781, 64), (793, 53)]
    colors = ([GOLD, SPARK, YOLK, IVORY, YOLK, IVORY, YOLK, SPARK, IVORY] if lit else
              ['0c6777', '36dada', '0d878e', '50eeea', '157287', '47e4e6', '158790',
               '75fff0', 'd5ffff'])
    frame.turn(O, Y, profile, colors, 16, LIGHT if lit else PAINT, smooth=.42)
    frame.turn(O, Y, [(783, 68), (792, 78), (802, 78), (812, 56), (822, 28)],
               [BLACK, IRON, BLUE, IRON, BLACK], 10)
    frame.turn(O, Y, [(814, 36), (826, 36), (836, 30), (843, 18)],
               [BRONZE, GOLD, SPARK], 10)
    for j in range(4):
        a = (j+.5)*pi/2
        p = (65*cos(a), 0, 65*sin(a))
        frame.rod(add(p, (0, 696, 0)), add(p, (0, 788, 0)), 6, GOLD, 6)


def casting(bell, clapper):
    # A single closed profile continues from the mouth to the undercut inner dome.
    bell.turn(O, Y, [(245, 177), (252, 189), (268, 189), (277, 177),
                     (285, 160), (302, 147), (312, 143), (318, 143), (325, 139),
                     (388, 121), (448, 116), (461, 117), (466, 121), (476, 121),
                     (484, 113), (506, 101), (520, 80), (530, 49), (531, 18),
                     (493, 18), (481, 78), (444, 92), (363, 100), (318, 116),
                     (275, 134), (245, 159)],
              [SHADOW, GOLD, SPARK, STRAW, GOLD, BRONZE, STRAW, BRONZE,
               [GOLD, GOLD, STRAW, STRAW], [STRAW, STRAW, GOLD, GOLD], BRONZE, GOLD,
               STRAW, SPARK, GOLD, STRAW, GOLD, BRONZE, DARK, DARK, DARK, BROWN, BROWN,
               WOODCUT, BRONZE, GOLD], 20, closed=True, smooth=.71)
    bell.turn(O, Y, [(515, 49), (533, 49), (539, 42), (548, 38), (578, 34), (602, 24)],
              [SHADOW, STRAW, GOLD, BRONZE, GOLD], 10)
    # Four enamel compass stars, with a warm lens at the crossing.
    for j in range(4):
        a = tau*j/4
        n, u = (cos(a), 0, sin(a)), (-sin(a), 0, cos(a))
        p = add(mul(n, 121), (0, 393, 0))
        edge = [(0, 56), (14, 16), (46, 0), (14, -16),
                (0, -56), (-14, -16), (-46, 0), (-14, 16)]
        rings = []
        for depth, scale in ((-4, 1), (5, 1), (9, .83)):
            ring = []
            for x, y in edge:
                # Wrap the inlay over both tapers of the bell.
                pos = point(p, u, Y, x*scale, y*scale)
                taper = .082 if y > 0 else .27
                ring.append(add(pos, mul(n, depth-scale*(taper*y+.004*x*x))))
            rings.append(ring)
        bell.loft(rings, [BRONZE, BLUE], PAINT)
        for k in range(8):
            bell.face([rings[-1][k-1], rings[-1][k], add(p, mul(n, 12))], IRON)
        bell.turn(p, n, [(5, 13), (13, 13), (17, 9)], [BRONZE, STRAW, SPARK], 10)
    clapper.turn(O, Y, [(169, 14), (178, 31), (197, 42), (221, 42), (235, 33),
                        (243, 15), (508, 14)],
                 [BLACK, IRON, BLUE, IRON, BLACK, BROWN], 10)
    clapper.turn(O, Y, [(198, 42), (202, 44), (213, 44), (217, 42)],
                 [BRONZE, GOLD, STRAW], 10)


def build(folder, lit=False):
    frame = Part('Float')
    bell = Part('Bell', (0, 580, 0), frame)
    clapper = Part('Clapper', (0, 490, 0), bell)
    wooden_float(frame)
    mooring(frame)
    arch(frame)
    casting(bell, clapper)
    beacon(frame, lit)
    # The clapper lags behind, strikes first one lip and then the other, and settles.
    swing = [(0, 0), (.08, -16), (.14, -20), (.21, -15), (.37, 13), (.43, 16),
             (.49, 13), (.66, -9), (.72, -11), (.79, -8), (.94, 6), (1, 7),
             (1.22, -3), (1.4, 1.5), (1.6, 0)]
    strike = [(0, 0), (.07, 19), (.135, 23.5), (.18, 16), (.24, 21), (.39, -23.5),
              (.44, -17), (.53, -19), (.68, 23), (.76, 13), (.83, 16), (.97, -15),
              (1.08, -8), (1.21, 8), (1.4, -4), (1.6, 0)]
    clips = {'toll': [(bell, Z, swing), (clapper, Z, strike)]}
    save(folder/('states/lit.glb' if lit else 'model.glb'), [frame, bell, clapper], clips)

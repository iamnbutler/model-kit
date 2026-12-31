# SPDX-License-Identifier: CC0-1.0
"""Redfin, a wind-up tin pike with three articulated sections and two jaw levers."""
from math import cos, sin, tau
from lathe import (X, Y, Z, METAL, PAINT, Part, add, centre, cross, mul, point, save, tint, unit)

INK, RUBBER, PETROL, SEA = '14152a', '232035', '12394b', '14727a'
BRONZE, BRASS, GOLD, GLINT = '9f4820', 'eb9429', 'ffca50', 'ffe790'
WINE, RED, SCARLET, POPPY = '870e31', 'd31137', 'ee2134', 'ff5237'
TOOTH, PEARL = 'fff0c1', 'fffef2'


def shell(part, stations, bands):
    # Height and beam change independently along the back. Each band wraps the belly.
    rings = [[(x, h+r*cos(tau*j/16), w*sin(tau*j/16)) for j in range(16)]
             for x, h, r, w in stations]

    def paint(i, j):
        b = bands[i]
        k = min((j-1) % 16, (-j)%16)
        if b == 'red':
            return [SCARLET, SCARLET, 'f5192d', RED, 'be1036', WINE, 'ffaf5b', TOOTH][k]
        if b == 'dark':
            return [SEA, PETROL, PETROL, PETROL, PETROL, INK, INK, INK][k]
        return tint(b, 1.12-.065*k)

    part.loft(rings, paint, PAINT, (WINE, WINE), .73)


def fin(part, pts, thickness, tip):
    # Scalloped fan made from a bevelled web and raised rays set inside the border.
    part.tablet(pts, thickness, [BRASS, GOLD, GLINT, PETROL], METAL, .86)
    middle = centre(pts)
    root = tuple(.47*x + .53*y for x,y in zip(pts[0], middle))
    for j in range(2, len(pts)):
        a = tuple(.79*x + .21*y for x, y in zip(pts[j], middle))
        b = tuple(.22*x + .78*y for x, y in zip(a, root))
        for s in (-1, 1):
            offset = mul(thickness, s*.48)
            part.rod(add(a, offset), add(b, offset), 3.4, tip if j == 2 else SEA, 5, PAINT)


def eyes(body, side):
    # Sight line tilted toward the sky so the pupils read in an overhead view.
    p = (245, 167, side*113)
    w = unit((.32, .64, side*.86))
    u = unit(cross(Y, w))
    v = cross(w, u)
    body.turn(p, w, [(-38, 73), (-8, 80), (5, 76), (11, 68), (14, 62)],
              [WINE, RED, BRONZE, GOLD, INK], 20)
    body.turn(p, w, [(11, 60), (19, 60), (27, 54), (33, 42), (36, 29)],
              ['f6a944', TOOTH, PEARL, PEARL], 20, PAINT)
    q = point(p, u, v, 16*side, -5)
    body.turn(q, w, [(27, 37), (37, 36), (43, 31), (46, 20)], [BRONZE, RUBBER, INK], 18, PAINT)
    for dx, dy, r, h in ((9, 14, 10, 47), (-13, -12, 4.5, 47)):
        body.turn(point(q, u, v, dx*side, dy), w, [(h-6, r), (h, .9*r)], PEARL, 10, PAINT)
    # Upswept visor in front of the eye socket.
    brow = [(-84, 62), (-61, 87), (37, 57), (68, 18), (52, 13), (-45, 42)]
    pts = [add(point(p, u, v, x*side, y), mul(w, 21)) for x, y in brow]
    body.tablet(pts, mul(w, 23), [WINE, WINE, POPPY, SCARLET], PAINT, .78)


def cheek(body, side):
    axis = mul(Z, side)
    # Laminated gills sweep over the collar.
    for i in range(3):
        x = 29+i*32
        z = (151 + i*2)*side
        pts = [(x-18, 132, z-8*side), (x, 131, z-8*side), (x+20, 89, z+3*side),
               (x+1, 46, z-4*side), (x-14, 47, z-4*side), (x, 89, z+3*side)]
        # Split at the elbow so the bevels stay convex.
        for half in ((0, 1, 2, 5), (2, 3, 4, 5)):
            body.tablet([pts[j] for j in half], mul(axis, 15), [BRONZE, WINE, BRASS, GOLD], METAL)
    p = (266, 87, 123*side)
    body.turn(p, axis, [(-20, 54), (20, 54), (26, 49), (30, 43), (32, 33)],
              [WINE, BRONZE, GOLD, BRASS, PETROL], 16)
    body.turn(p, axis, [(31, 24), (38, 24), (43, 20)], [BRONZE, GLINT, GOLD], 8)
    body.rod(add(p, (-12, -6, 43*side)), add(p, (12, 6, 43*side)), 4, BRONZE, 6)


def jaws(lower, upper):
    # Both levers share the bronze hinge. Their facing sides follow the tooth rail.
    for sign, part in ((1, upper), (-1, lower)):
        if sign > 0:
            sections = [(262, 92, 94, 128), (342, 108, 82, 123), (423, 126, 55, 105),
                        (538, 150, 47, 91), (574, 158, 46, 78), (594, 162, 29, 49)]
        else:
            sections = [(263, 95, 89, 125), (340, 79, 78, 122), (440, 51, 65, 112),
                        (548, 29, 51, 102), (594, 27, 40, 88), (616, 35, 27, 53)]
        outline = [(1, 0), (.94, .56), (.74, .86), (.44, 1), (.18, 1),
                   (0, .94), (0, .76), (.09, .61), (.12, 0)]
        outline += [(y, -z) for y, z in outline[-2:0:-1]]
        rings = [[(x, h + sign*height*y, sign*width*z) for y, z in outline]
                 for x, h, height, width in sections]
        paints = ([SCARLET, SCARLET, RED, WINE, BRASS, GOLD, '720b2d', '3b1027'] if sign > 0 else
                  [WINE, RED, SCARLET, POPPY, BRASS, GOLD, '951337', '511028'])
        part.loft(rings, lambda i, j: paints[min((j-1) % 16, (-j)%16)], PAINT, (WINE, RED), .42)
        for side in (-1, 1):
            for j in range(4):
                x = 379 + j*55 + (24 if sign < 0 else 0)
                width = (117 - j*8 if sign > 0 else 101 - j*6)
                h = (115 + j*11.7 if sign > 0 else 63-j*11.5)
                length = [24, 35, 42, 51][j] * (1 if sign > 0 else .92)
                # A broad ivory face with a honey-coloured inner facet.
                base = (x, h+sign*6, side*width*.88)
                tip = (x-8, h-sign*length, side*(width*.88-4))
                rings = [[add(p, (a*dx, a*sign*dx*.2, a*dz*sign)) for dx, dz in
                          ((-22, -7), (20, -8), (20, 8), (-22, 7))]
                         for p, a in ((base, 1), (tip, .09))]
                part.loft(rings, [TOOTH], PAINT, (TOOTH, PEARL))
    # Offset incisors along the leading edge. The upper pair straddles the lower one.
    for part, x, h, sign, offsets in ((upper, 582, 162, 1, (-34, 34)),
                                       (lower, 605, 29, -1, (0,))):
        for z in offsets:
            rings = [[(x+dx*scale, y, z+dz*scale*sign) for dx, dz in
                      ((-8, -21), (8, -21), (8, 21), (-8, 21))]
                     for y, scale in ((h+11*sign, 1), (h-39*sign, .07))]
            part.loft(rings, [TOOTH], PAINT, (TOOTH, PEARL))
    for side in (-1, 1):
        # A pair of laid-in chevrons doubles as a heading mark from above.
        for x, paint in ((384, BRASS), (426, GOLD)):
            pts = []
            for dx, z in ((0, 53), (21, 53), (58, 0), (37, 0)):
                top = 181+(.14*(x+dx-423) if x+dx >= 423 else -.11*(x+dx-423))
                pts.append((x+dx, top-.057*z, z*side))
            upper.tablet(pts, (0, 7, 0), [WINE, BRONZE, BRASS, paint], METAL, .9)
        q, n = (527, 193, 58*side), unit((-.14, .88, side*.58))
        upper.turn(q, n, [(-6, 15), (4, 15), (7, 11)], [WINE, POPPY, WINE], 10, PAINT)
        upper.turn(q, n, [(7, 9), (8, 9)], INK, 10, PAINT)


def keyhole(body, key):
    p = key.pivot
    body.turn(p, Y, [(-26, 56), (-1, 56), (5, 48), (9, 39), (12, 33)],
              [BRONZE, GOLD, BRASS, GLINT, PETROL], 16)
    key.turn(p, Y, [(6, 22), (20, 22), (23, 15), (76, 15), (85, 24), (103, 24)],
             [PETROL, GLINT, BRASS, GOLD, BRASS, GOLD], 12)
    u = (cos(.37), 0, -sin(.37))
    normal = cross(u, Y)
    for side in (-1, 1):
        center = point(p, u, Y, 47*side, 116)
        key.turn(center, normal, [(-12, 47), (-8, 54), (8, 54), (12, 47), (12, 33),
                                  (8, 28), (-8, 28), (-12, 33)],
                 [GOLD, BRASS, GLINT, GOLD, BRASS, BRONZE, BRASS, GOLD], 16, closed=True)


def build(folder):
    body = Part('Redfin')
    hinge = (266, 87, 0)
    lower, upper = Part('Jaw', hinge, body), Part('UpperJaw', hinge, body)
    stem = Part('TailStock', (-142, 67, 0), body)
    tail = Part('TailFan', (-331, 79, 0), stem)
    key = Part('WindKey', (-53, 211, 0), body)
    shell(body, [(-208, 67, 58, 60), (-157, 67, 99, 101), (-132, 67, 110, 110),
                 (-117, 67, 117, 120), (-102, 67, 122, 125), (-51, 70, 141, 143),
                 (70, 77, 159, 158), (158, 82, 163, 159), (218, 84, 157, 156),
                 (267, 87, 137, 142), (312, 102, 111, 124), (348, 118, 65, 99)],
          ['dark', BRONZE, GOLD, BRASS, 'red', 'red', 'red', 'red', 'red', 'red', WINE])
    shell(stem, [(-369, 79, 41, 44), (-328, 79, 61, 60), (-318, 79, 65, 63),
                 (-302, 79, 69, 66), (-248, 76, 84, 84), (-184, 70, 99, 97),
                 (-172, 70, 97, 95), (-148, 70, 75, 74), (-125, 70, 51, 53)],
          ['dark', BRASS, GOLD, 'red', 'red', BRONZE, 'dark', 'dark'])
    shell(tail, [(-455, 82, 38, 27), (-396, 79, 57, 52), (-360, 79, 62, 58),
                 (-348, 79, 62, 58), (-311, 79, 30, 34)],
          ['red', 'red', BRASS, 'dark'])
    jaws(lower, upper)
    keyhole(body, key)
    for side in (-1, 1):
        eyes(body, side)
        cheek(body, side)
        # Paired swept fins with lifted tips.
        fin(body, [(111, 40, side*110), (22, 50, side*223), (-143, 60, side*304),
                   (-118, 45, side*184), (-57, 38, side*119)], (0, 31, -3*side), GOLD)
        for x, y, z in ((-71, 112, 133), (135, 91, 158), (135, 143, 146)):
            body.turn((x, y, z*side), (0, .28, side), [(-8, 11), (5, 11), (9, 7)],
                      [BRONZE, GOLD, GLINT], 8)

    fin(stem, [(-171, 137, 0), (-212, 221, 0), (-351, 270, 0),
               (-321, 167, 0), (-286, 124, 0)], (0, 0, 38), GOLD)
    for s in (-1, 1):
        fin(tail, [(-374, 79, 0), (-457, 79+s*91, 0), (-619, 79+s*170, 0),
                   (-589, 79+s*73, 0), (-512, 79-s*5, 0)], (0, 0, 48), SCARLET)

    wave = lambda angle, lag: [(i*.025, angle*sin(tau*i/32-lag)) for i in range(33)]
    turns = [(i*.025, -360*(i/32 - .018*sin(tau*i/8))) for i in range(33)]
    bite = [(0, 0), (.07, -.61), (.15, -1), (.19, -.96), (.23, .74),
            (.25, 1), (.31, 1), (.36, .64), (.44, .12), (.5, 0)]
    clips = {'swim': [(stem, Y, wave(12, 0)), (tail, Y, wave(23, 1.4)), (key, Y, turns)],
             'nip': [(lower, Z, [(t, 9*a) for t, a in bite]),
                     (upper, Z, [(t, -9*a) for t, a in bite])]}
    save(folder/'model.glb', [body, lower, upper, stem, tail, key], clips)

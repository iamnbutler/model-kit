"""Freestanding shops, riverside inn and houses along Beckford's hill.

From the checkout root with the builders dependencies installed, run
python builders/models/beck_houses.py -o _work/beckford [beck-lattice-shop ...]
The origin sits on the ground in the centre of the enclosed plan. Doors face +Z.
"""

import argparse
import json
import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))

import numpy as np
import town_finish as town
from beck_houses_close import clockmaker, parget, physic
from beck_houses_detail import (
    BLUE,
    BRASS,
    BRICK,
    COAL,
    EVERGREEN,
    FLINT,
    GILT,
    GOLD,
    INDIGO,
    IVORY,
    MILK,
    OLIVE,
    PITCH,
    PLUM,
    SAFFRON,
    SAGE,
    SANDSTONE,
    SCARLET,
    SLATE,
    TERRA,
    WHEAT,
    House,
    entry,
    field,
    finish,
    hanging_sign,
    hood,
    lantern,
    pitched,
    rainpipe,
    sash,
    windowcase,
)
from beck_houses_river import maltings, sail_loft
from mesh import Mesh, V, X, Y, Z, rot, tint
from streets import round_door, threshold
from thimblewick import BOTH, CUT, DARK, OAK, disc, flowerbox, panel, stud, vine


def lattice(far):
    """The shears over the display identify a tailor's shop."""
    house = House(4.54, 5.16, 5.731, 2.582, MILK, TERRA, far, jetty=0.245, timber=PITCH)
    front, right, rear, left = house.walls
    f, r, b, l = house.top
    house.corners(PITCH, upper=False)
    house.chimney(-0.815, -1.462)
    round_door(front, -1.252, 0.145, 1.07, 2.431, BLUE, far, frame=PITCH)
    threshold(front, -1.252, 1.327)
    windowcase(front, 0.843, 2.248, PITCH, far, stock="tailor")
    panel(front, -0.363, 1.56, 0.142, 0.138, 2.529, 0.18, PITCH)
    lantern(front, -1.983, 2.108, far)
    hanging_sign(front, 1.694, 3.184, far, "shears", BLUE)
    for i in BOTH:
        sash(f, i * 0.716, 4.437, 1.002, 1.474, PITCH, far, lead=True)
        disc(f, i * 1.887, 3.666, 0.125, 0.144, COAL, 10, 0.15)
        if not far:
            stud(f, i * 1.887, 3.666, 0.151)
            town.cut_beam(f, 0, 5.787, 0.144, 0.511, 0.777, i, PITCH, 0.179)
    sash(f, 0, 6.564, 0.717, 0.887, PITCH, far, lead=True)
    flowerbox(f, 0, 5.81, 0.873, far)
    field(f, 0, 7.486, 0.083, 0.133, 1.029, PITCH)
    for side, top in [(left, l), (right, r)]:
        for x in (-1.533, 0, 1.533):
            sash(top, x, 4.397, 0.882, 1.31, PITCH, far, lead=True, flowers=x == 0 and side is right)
        sash(side, -1.245, 1.632, 1.29, 1.385, PITCH, far, lead=True)
        if side is right:
            windowcase(side, 1.049, 2.124, PITCH, far, stock="tailor")
        else:
            sash(side, 1.355, 1.635, 0.943, 1.336, PITCH, far, lead=True)
        rainpipe(side, 2.221, 5.39, 0.492, far, 0.245)
    field(b, 0, 6.848, 0.072, 0.147, 2.33, PITCH)
    entry(rear, 1.165, PLUM, far, trim=PITCH, glass=False)
    sash(rear, -1.031, 1.661, 1.204, 1.457, PITCH, far, lead=True)
    for i in BOTH:
        sash(b, i * 1.103, 4.379, 1.292, 1.467, PITCH, far, lead=True)
    return house.done()


def passage(m, r, spring, length, top, far):
    """A real vaulted passage between two wings. The voussoirs line both ends."""
    depth = 0.5 * length
    new = np.linspace(0, pi, 10 if far else 16)

    def ring(t, rad, z):
        return V(rad * cos(t), spring + rad * sin(t), z)

    for i, (a, b) in enumerate(pairwise(new)):
        normal = V(-cos((a + b) * 0.5), -sin((a + b) * 0.5), 0)
        inside = [ring(t, r, z) for t, z in ((a, -depth), (a, depth), (b, depth), (b, -depth))]
        m.face(inside, "b18259", normal)
        for s in BOTH:
            z = s * depth
            p, q = ring(a, r, z), ring(b, r, z)
            m.face([p, q, V(q[0], top, z), V(p[0], top, z)], WHEAT, Z * s)
            # The keystone projects proud of the other wedges at the crown.
            key = i == (len(new) - 2) // 2
            out = 0.262 if key else 0.21
            corner = r + (0.311 if key else 0.227)
            stones = [
                ring(t, rd, z + s * out)
                for t, rd in ((a, r - 0.018), (b, r - 0.018), (b, corner), (a, corner))
            ]
            col = (MILK, IVORY, IVORY)[i % 3]
            m.face(stones, col, s * Z)
            for j, k in enumerate((normal, -X, -normal, X)):
                if j % 2 and not key:
                    continue
                if j % 2:
                    k = V(sin((a + b) * 0.5), -cos((a + b) * 0.5), 0) * (1 if j == 3 else -1)
                p, q = stones[j], stones[(j + 1) % 4]
                m.face([p, q, q - Z * s * (out + 0.027), p - Z * s * (out + 0.027)], col, k)

    # Interior protection rails at wheel height and two gaslights on the piers.
    for i in BOTH:
        m.box((i * r, 0.284, 0), (0.115, 0.126, length - 0.045), PITCH)
        m.box((i * r, 0.09, 0), (0.155, 0.154, length), SANDSTONE)
        if not far:
            c = Mesh()
            lantern(c, 0, 2.022, False, 0.281)
            m.put(c, V(i * r, 0, 0.614), rot(-i * 90))


def coach(far):
    """Twin attic rooms and a broad passage through the old posting house."""
    w, d = 6.64, 5.89
    h = 6.561
    spring = 2.222
    radius = 1.34
    top = 3.907
    m = Mesh(ao=0.21)
    peak = pitched(m, w, d, h, 2.692, SAFFRON, TERRA, far, across=True, bottom=top)
    m.box((0, top - 0.037, 0), (w + 0.183, 0.184, d + 0.183), MILK)
    m.box((0, top + 0.09, 0), (w + 0.101, 0.076, d + 0.101), IVORY)
    m.box((0, h - 0.147, 0), (w + 0.242, 0.258, d + 0.242), IVORY)
    if not far:
        m.box((0, h - 0.297, 0), (w + 0.161, 0.084, d + 0.161), SANDSTONE)
    passage(m, radius, spring, d, top, far)
    for s in BOTH:
        wing = w / 2 - radius
        centre = s * (radius + wing * 0.5)
        m.box((centre, top * 0.5, 0), (wing, top, d), WHEAT, skip="y")
        m.box((centre, 0.21, 0), (wing + 0.099, 0.42, d + 0.109), "967a63")
        m.box((centre, 2.244, 0), (wing + 0.105, 0.171, d + 0.143), MILK)
        town.stack(m, s * 2.726, 0, h - 0.162, peak + 0.307, not far)
        if far:
            for t in BOTH:
                p = V(s * 2.726 + t * 0.192, peak + 0.307, 0)
                m.cylinder(p - Y * 0.012, p + Y * 0.45, 0.14, TERRA, 5, caps=(False, True))
        hood(m, s * 1.54, d / 2 - 0.209, h + 0.336, 1.416, far, IVORY, SAFFRON)
        side = Mesh()
        for j in BOTH:
            sash(side, j * 1.624, 1.387, 0.825, 1.315, PITCH, far)
            sash(side, j * 1.541, 5.177, 1.009, 1.535, MILK, far)
        sash(side, 0, 7.364, 0.798, 0.823, MILK, far)
        sash(side, 0, 1.49, 1.12, 1.043, PITCH, far, lead=True)
        m.put(side, X * s * (w / 2), rot(90 * s))
    for i in (0, 2):
        front = Mesh()
        for s in BOTH:
            centre = s * (w / 4 + radius / 2)
            if (i == 0) == (s == 1):
                entry(front, centre, BLUE, far, w=0.897, trim=MILK)
            else:
                sash(front, centre, 1.374, 1.117, 1.361, EVERGREEN, far, flowers=i == 0)
            panel(front, centre, 2.843, 0.132, 0.914, 0.531, 0.149, PITCH)
            for k in BOTH:
                panel(front, centre + 0.225 * k, 2.843, 0.147, 0.386, 0.415, 0.049, GOLD)
            for x in (radius + 0.091, w / 2 - 0.129):
                field(front, s * x, spring * 0.5 + 0.017, 0.194, 0.242, spring, MILK)
                panel(front, s * x, 2.202, 0.239, 0.314, 0.215, 0.278, IVORY)
                panel(front, s * x, 0.256, 0.244, 0.316, 0.458, 0.278, IVORY)
            sash(front, s * 2.507, 5.161, 1.037, 1.63, MILK, far)
            rainpipe(front, s * 3.176, h - 0.279, 0.245, far, pier=0.182)
        for s in BOTH:
            sash(front, s * 0.831, 5.161, 1.037, 1.63, MILK, far)
        if i == 0:
            # Small rosette at the centre of the passage, between the sashes.
            disc(front, 0, 5.472, 0.076, 0.211, CUT, 10, 0.131)
            disc(front, 0, 5.472, 0.108, 0.155, GILT, 8)
        m.put(front, V(0, 0, d / 2 if i == 0 else -d / 2), rot(90 * i))
    return finish(m, far)


def craft(far):
    """Celadon-painted joinery and a gilt pitcher outside the pottery."""
    house = House(4.94, 5.15, 5.366, 2.378, MILK, "8d5146", far, across=True, timber=SAGE)
    front, right, rear, left = house.walls
    house.chimney(-1.792, -0.341, 0.314)
    house.corners(SAGE)
    entry(front, 1.469, EVERGREEN, far, trim=SAGE)
    windowcase(front, -0.676, 2.342, EVERGREEN, far)
    hanging_sign(front, -2.017, 3.204, far, "jug", EVERGREEN)
    for k in BOTH:
        hood(house.body, 1.121 * k, 2.545, 5.634, 1.578, far, SAGE, MILK, top="7e4231")
        sash(front, k * 1.115, 4.252, 1.032, 1.29, SAGE, far, flowers=k == 1)
        rainpipe(front, k * 2.192, 5.061, 0.252, far)
    for side in (right, left):
        for k in BOTH:
            sash(side, k * 1.23, 4.203, 0.817, 1.236, SAGE, far, shutters=EVERGREEN if k == 1 else False)
        if side is left:
            sash(side, 0.63, 1.57, 1.069, 1.436, SAGE, far)
            sash(side, -1.017, 1.57, 1.069, 1.436, SAGE, far)
        else:
            windowcase(side, -0.724, 2.393, SAGE, far, stock="vases")
            sash(side, 1.489, 1.642, 0.747, 1.269, SAGE, far, lead=True)
        sash(side, 0, 6.098, 0.808, 0.785, EVERGREEN, far, lead=True)
    for k in BOTH:
        sash(rear, k * 1.186, 4.205, 1.09, 1.287, SAGE, far)
    sash(rear, 1.129, 1.63, 1.116, 1.325, EVERGREEN, far)
    round_door(rear, -1.071, 0.139, 1.188, 2.388, CUT, far, frame=EVERGREEN)
    threshold(rear, -1.071, 1.457)
    return house.done()


def pavilion(house):
    """Corner terrace, with a sagging canvas rain fly and turned railing."""
    far = house.far
    front = house.front
    right = house.right
    x0, x1 = -2.32, 3.56
    y = 0.285
    z0 = house.d / 2
    z1 = 3.615
    m = house.body
    # Deck returns along the east elevation. Boards run seaward on both sides.
    m.box(((x0 + x1) / 2, y * 0.5 + 0.008, (z0 + z1) / 2), (x1 - x0, y - 0.016, z1 - z0), OAK)
    m.box(((x1 + house.w / 2) / 2, 0.138, (z0 - 0.518) / 2), (x1 - house.w / 2, 0.252, z0 + 0.518), OAK)
    if not far:
        for i in range(16):
            dx = (x1 - x0) / 16
            x = x0 + (i + 0.5) * dx
            m.box(
                (x, y, (z0 + z1) / 2),
                (dx - 0.012, 0.046, z1 - z0 - 0.009),
                tint(CUT, 0.94 + 0.042 * (i % 4)),
            )
        for i in range(8):
            dz = (z0 + 0.518) / 8
            m.box(
                ((x1 + house.w / 2) / 2, y - 0.012, -0.518 + (i + 0.5) * dz),
                (x1 - house.w / 2 - 0.01, 0.058, dz - 0.012),
                CUT,
            )
    rail_top, rail_height, rail_depth = 2.746, 0.124, 0.163
    rail_z = z1 - 0.117
    for x in (x0 + 0.084, x1 - 0.084):
        m.box((x, 1.49, rail_z), (0.123, 2.47, 0.121), PITCH)
        m.box((x, 2.574, rail_z), (0.155, 0.064, 0.157), BRASS)
    m.box(
        ((x0 + x1) * 0.5, rail_top - rail_height / 2, rail_z),
        (x1 - x0 + 0.074, rail_height, rail_depth),
        OAK,
    )
    for p, q, count in [
        (V(x0 + 0.078, 0, rail_z), V(-1.88, 0, rail_z), 2),
        (V(-0.541, 0, rail_z), V(x1 - 0.078, 0, rail_z), 14),
        (V(x1 - 0.078, 0, rail_z), V(x1 - 0.078, 0, -0.39), 13),
        (V(x1 - 0.078, 0, -0.39), V(house.w / 2 - 0.012, 0, -0.39), 4),
    ]:
        for i in range(count + 1):
            v = p + (q - p) * i / count
            if i == 0 and (q - p)[0] <= 0:
                continue
            if i in (0, count) and v[0] in (x0 + 0.078, x1 - 0.078) and v[2] > 3:
                continue
            if far and i % 2 and i != count:
                continue
            size = 0.092 if i in (0, count) else 0.045
            m.box(v + Y * 0.732, (size, 0.938, size), COAL)
        m.beam(p + Y * 1.195, q + Y * 1.195, 0.081 if q[0] != p[0] else 0.093, 0.102, CUT, Y)
        if not far:
            m.beam(p + Y * 0.425, q + Y * 0.425, 0.045, 0.024, COAL, Y)

    # Compact front step and a small oak table set into the corner.
    m.box((-1.213, 0.071, z1 - 0.033), (1.252, 0.142, 0.318), SANDSTONE)
    m.cylinder((2.839, 0.234, 2.771), (2.839, 1.003, 2.771), 0.073, COAL, 6)
    m.cylinder((2.839, 0.976, 2.771), (2.839, 1.051, 2.771), 0.408, CUT, 9)
    # Rear stretcher and short return on the balcony.
    field(front, 0, 3.233, 0.176, 4.692, 0.142, OAK)
    m.box((2.873, 3.211, z0 + 0.08), (1.38, 0.114, 0.152), OAK)
    m.box((x1 - 0.075, 1.857, z0 + 0.08), (0.131, 2.792, 0.128), PITCH)
    m.box((x1 - 0.075, 0.387, z0 + 0.08), (0.177, 0.231, 0.185), OAK)
    # A pair of cantilevered knees bear the end away from the masonry.
    for x in (-1.617, 0.147):
        right.beam((x, 0.09, 0.066), (x, 0.237, 0.82), 0.128, 0.123, OAK, X)
    # Tension the canvas over the straight outside edge of the rail. The
    # crosswise sag belongs in the free span and the hem, away from the timber.
    n = 6 if far else 12
    start_z = z0 + 0.093
    fold_z = rail_z + rail_depth / 2

    def corner(i, t):
        x = x0 + (x1 - x0) * i / n
        start_y = 3.254 - 0.03 * sin(i * pi / n)
        height = rail_top + (start_y - rail_top) * (1 - t) - 0.14 * sin(t * pi)
        return V(x, height, start_z + (fold_z - start_z) * t)

    def hem(i):
        return corner(i, 1) + V(0, -0.012 - 0.014 * sin(i * pi / n), z1 - 0.003 - fold_z)

    def ribbon(pts, col):
        m.face(pts, col, Y)
        m.face(list(reversed(pts)), tint(col, 0.76), -Y)

    for i in range(n):
        col = (SCARLET, "b53c34", "c34b38")[i % 3]
        for j, k in pairwise(np.linspace(0, 1, 3 if far else 5)):
            ribbon([corner(i, j), corner(i + 1, j), corner(i + 1, k), corner(i, k)], col)
        p, q = hem(i), hem(i + 1)
        ribbon([corner(i, 1), corner(i + 1, 1), q, p], col)
        lip = [p, q, q - Y * 0.153, (p + q) * 0.5 - Y * 0.212, p - Y * 0.153]
        m.face(lip, col, Z)
        m.face(lip, tint(col, 0.76), -Z)


def inn(far):
    """Blue inn with a sheltered terrace returning around the river corner."""
    house = House(4.94, 4.46, 6.672, 2.166, BRICK, "925040", far, timber=PITCH)
    front, right, rear, left = house.walls
    house.chimney(-0.807, -1.446, 0.668)
    for p, c, uv, norm, n, g in house.body.faces:
        if n[2] > 0.999 and np.allclose(p[:, 2], house.d / 2):
            from mesh import rgb

            c[:] = rgb(INDIGO)
    # The deep blue faces the river. Windows in the return are set in red brick.
    door = Mesh()
    entry(door, -1.24, PLUM, far, trim=MILK)
    front.put(door, Y * 0.192)
    sash(front, 1.014, 1.658, 1.475, 1.606, IVORY, far)
    for side in BOTH:
        sash(front, 1.212 * side, 4.705, 1.16, 1.749, MILK, far, trim=True)
        panel(front, 1.212 * side, 3.647, 0.24, 1.736, 0.161, 0.258, PLUM)
    sash(front, 0, 7.214, 0.804, 0.982, MILK, far)
    field(front, 0, 5.983, 0.136, 1.582, 0.566, PLUM)
    panel(front, 0, 5.983, 0.171, 1.437, 0.456, 0.074, PITCH)
    # A hand-painted sun over waves on the old inn board.
    disc(front, 0, 6.049, 0.207, 0.111, GILT, 10, 0.046)
    for k in BOTH:
        for j in (0, 1):
            panel(front, k * 0.364, 5.872 + j * 0.165, 0.208, 0.404 - 0.091 * j, 0.048, 0.052, GILT)
    pavilion(house)
    # Planter hanging from the outside of the front railing.
    planted = Mesh()
    flowerbox(planted, 0, 0.956, 1.014, far)
    house.body.put(planted, V(1.303, 0, 3.46), scale=(1, 1, 0.7))
    for side in (right, left):
        for i in BOTH:
            sash(side, 1.065 * i, 4.58, 1.187, 1.835, MILK, far, flowers=i == -1 and side is right)
            if side is right and i == -1:
                door = Mesh()
                entry(door, -1.093, BLUE, far, trim=IVORY)
                side.put(door, Y * 0.192)
            else:
                sash(side, 1.053 * i, 1.667, 1.21, 1.692, IVORY, far)
        rainpipe(side, 1.934, 6.374, 0.236, far)
    round_door(rear, -1.002, 0.145, 1.295, 2.493, EVERGREEN, far)
    threshold(rear, -1.002, 1.466)
    sash(rear, 1.18, 1.48, 1.132, 1.276, PITCH, far)
    for i in BOTH:
        sash(rear, 1.25 * i, 4.52, 1.109, 1.721, IVORY, far)
    sash(rear, 0, 7.207, 0.703, 0.909, IVORY, far)
    return house.done()


def canted_bay(a, x, y, w, h, paint, far):
    """A three-light bay, finished with a shallow folded lead cap."""
    run = 0.338 if paint == OAK else 0.543

    def corners(s):
        return [V(x - s * w * 0.499, 0, -0.04), V(x - s * w * 0.337, 0, run)]

    profile = corners(1) + corners(-1)[::-1]
    for j, (p, q) in enumerate(pairwise(profile)):
        u = q - p
        length = np.linalg.norm(u)
        face = Mesh()
        face.box((0, y - 0.136, 0), (length, h + 0.531, 0.091), paint)
        sash(
            face, 0, y, length - 0.164, h, DARK if paint == OAK else paint, far, lead=paint == OAK, bay=True
        )
        turn = rot(np.degrees(np.arctan2(-u[2], u[0])))
        a.put(face, (p + q) * 0.5, turn)
        if j in (1, 2):
            a.box(p + Y * (y - 0.107), (0.176, h + 0.577, 0.189), paint)
    for level, col, dy, ratio in [
        (y - h * 0.5 - 0.359, paint, 0.093, 1.112),
        (y + h * 0.5 + 0.156, paint, 0.124, 1.073),
        (y + h * 0.5 + 0.249, SLATE, 0.101, 1.097),
    ]:
        pts = [(p - x * X) * ratio + V(x, level, 0) for p in profile]
        a.face(pts, col, Y)
        a.face([p - dy * Y for p in pts], col, -Y)
        for p, q in pairwise(pts):
            a.face([p, q, q - dy * Y, p - dy * Y], col, np.cross(q - p, Y))


def chimney(far):
    """A red-brick house with two clustered chimneys and a canted parlour window."""
    house = House(5.08, 5.50, 5.989, 2.461, BRICK, SLATE, far, across=True, timber=SANDSTONE)
    front, right, rear, left = house.walls
    for i in BOTH:
        house.chimney(i * 1.905, -0.12, 0.932)
        # Slate bands below the matching groups of pots.
        house.body.box((i * 1.905, house.peak + 0.191, -0.12), (0.687, 0.171, 0.687), SLATE)
    entry(front, -1.523, PLUM, far, trim=MILK, glass=False)
    lantern(front, -0.689, 2.225, far, 0.427)
    canted_bay(front, 0.901, 1.492, 2.41, 1.367, IVORY, far)
    # Chamfered masonry follows the parlour sill down to the paving.
    pts = [
        V(0.901 + x, 0.013, z)
        for x, z in [(-1.183, -0.009), (-0.801, 0.547), (0.801, 0.547), (1.183, -0.009)]
    ]
    for p, q in pairwise(pts):
        front.face([p, q, q + Y * 0.427, p + Y * 0.427], SANDSTONE, np.cross(q - p, Y))
    front.face(pts, SANDSTONE, -Y)
    front.face([p + Y * 0.427 for p in pts], IVORY, Y)
    for i in BOTH:
        sash(front, i * 1.234, 4.432, 1.098, 1.769, MILK, far, trim=True)
        rainpipe(front, i * 2.267, 5.686, 0.21, far)
    flowerbox(front, 1.234, 3.336, 1.156, far)
    for side in (right, left):
        for i in BOTH:
            sash(side, i * 1.307, 4.428, 1.137, 1.647, IVORY, far)
        sash(side, 0, 6.798, 0.785, 1.131, IVORY, far, lead=True)
        sash(side, -1.365, 1.568, 1.104, 1.304, IVORY, far, shutters=EVERGREEN)
        sash(side, 1.25, 1.58, 1.128, 1.246, IVORY, far)
    vine(
        right,
        [
            V(x, y, z)
            for x, y, z in [
                (-0.185, 0.35, 0.071),
                (-0.19, 0.661, 0.106),
                (-0.067, 0.934, 0.091),
                (-0.147, 1.204, 0.119),
                (-0.302, 1.481, 0.102),
                (-0.186, 1.803, 0.107),
                (-0.071, 2.059, 0.111),
                (-0.142, 2.31, 0.103),
                (0.033, 2.583, 0.105),
                (0.297, 2.708, 0.118),
                (0.543, 2.741, 0.119),
            ]
        ],
        far,
    )
    entry(rear, -1.297, EVERGREEN, far, trim=CUT)
    sash(rear, 1.129, 1.747, 1.232, 1.332, MILK, far)
    for i in BOTH:
        sash(rear, i * 1.162, 4.503, 1.076, 1.57, IVORY, far)
    return house.done()


def flint(far):
    """Flint walls, buff quoins and a gilded quill for a stationer's bookshop."""
    house = House(5.03, 5.06, 5.583, 2.21, FLINT, "534e58", far, across=True, timber="b89470")
    front, right, rear, left = house.walls
    house.chimney(1.678, -1.032, 0.425)
    for k in BOTH:
        for u in BOTH:
            p = V(k * (house.w / 2 - 0.088), 0.314, u * (house.d / 2 - 0.081))
            if far:
                house.body.box(p + Y * 2.536, (0.371, 5.072, 0.37), "ce9f75")
            else:
                for i in range(15):
                    house.body.box(
                        p + Y * (0.177 + i * 0.338),
                        (0.469 if i % 2 else 0.371, 0.321, 0.377 if i % 2 else 0.48),
                        ("d4ab83", "be8f68", "cca074")[i % 3],
                    )
    entry(front, -1.536, BLUE, far, trim=COAL, glass=False)
    windowcase(front, 0.764, 2.615, COAL, far, stock="books")
    field(front, 0, 2.786, 0.181, 4.541, 0.323, BLUE)
    for k in BOTH:
        panel(front, k * 1.104, 2.804, 0.257, 1.878, 0.048, 0.083, GILT)
        sash(front, k * 1.083, 4.223, 0.957, 1.427, IVORY, far, trim=True)
    disc(front, 0, 2.814, 0.222, 0.107, GILT, 8, 0.07)
    hanging_sign(front, -1.994, 3.672, far, "quill", BLUE)
    for side in (left, right):
        for k in BOTH:
            sash(side, k * 1.136, 4.295, 1.005, 1.326, IVORY, far)
            sash(side, k * 1.122, 1.634, 0.971, 1.267, EVERGREEN, far, lead=True)
        sash(side, 0, 6.233, 0.779, 0.958, BLUE, far)
    entry(rear, 0.983, CUT, far)
    flowerbox(right, -1.136, 3.324, 1.016, far)
    sash(rear, -1.154, 1.564, 0.868, 1.249, PITCH, far)
    for k in BOTH:
        sash(rear, k * 1.054, 4.224, 0.963, 1.402, IVORY, far, shutters=OLIVE)
    return house.done()


def hall(far):
    """Jettied weavers' hall with a row of shaped knees under the wall plate."""
    house = House(5.82, 5.6, 5.806, 2.976, MILK, "714d3f", far, jetty=0.357, timber=PITCH)
    house.chimney(-1.325, -1.772, 0.448)
    house.corners(PITCH)
    front, rear = house.front, house.rear
    for i, (side, up) in enumerate(zip(house.walls, house.top)):
        edge = (house.d if i % 2 else house.w) / 2 + house.j - 0.086
        for x in (-edge * 0.344, edge * 0.344):
            field(up, x, 4.405, 0.099, 0.145, 2.617, PITCH)
        for k in (-1, 0, 1):
            x = k * edge * 0.666
            for s in BOTH:
                if not far or i == 0:
                    town.cut_beam(
                        up, x + s * (edge / 3 - 0.053), 5.09, 0.122, 0.564, 0.537, -s, PITCH, 0.147
                    )
            if i == 0 and k == 0:
                canted_bay(up, 0, 4.266, 1.694, 1.107, OAK, far)
                for d in BOTH:
                    bracket = Mesh()
                    town.cut_beam(bracket, 0, 3.063, 0.12, 0.292, 0.374, col=PITCH, d=0.236)
                    up.put(bracket, V(d * 0.43, 0, 0), rot(-90))
            else:
                sash(up, x, 4.202, 1.084, 1.233, OAK, far, lead=True)
        if i % 2 == 0:
            for j in BOTH:
                field(up, j * 0.937, 6.646, 0.077, 0.15, 1.968, PITCH)
            sash(up, 0, 6.691, 0.962, 0.978, OAK, far, lead=True)
            field(up, 0, 7.86, 0.067, 0.173, 1.214, PITCH)
        if i in (1, 3):
            for j in (-1, 1):
                field(side, 0.791 * j, 1.565, 0.103, 0.147, 2.578, PITCH)
                sash(side, 1.786 * j, 1.514, 0.927, 1.372, PITCH, far, lead=True)
            sash(side, 0, 1.551, 0.639, 0.857, PITCH, far, lead=True)
    round_door(front, 0, 0.142, 1.47, 2.507, PLUM, far, frame=PITCH, stones=True)
    # Propped knees under the jetties, and a creeper along the shaded landing.
    vine(
        front,
        [
            V(x, y, z)
            for x, y, z in [
                (-2.817, 1.507, 0.16),
                (-2.768, 1.801, 0.191),
                (-2.626, 2.108, 0.159),
                (-2.714, 2.383, 0.185),
                (-2.595, 2.603, 0.172),
                (-2.361, 2.694, 0.166),
                (-2.087, 2.751, 0.218),
            ]
        ],
        far,
    )
    threshold(front, 0, 1.872)
    for s in BOTH:
        field(front, s * 1.109, 1.579, 0.123, 0.172, 2.608, PITCH)
        sash(front, s * 1.944, 1.48, 0.981, 1.217, PITCH, far, lead=True)
    entry(rear, -1.592, CUT, far, trim=PITCH)
    sash(rear, 1.317, 1.643, 1.509, 1.311, PITCH, far, lead=True)
    return house.done()


PLANS = {
    "beck-parget-house": (
        parget,
        "Sparrow House",
        "house jetty historic lime plaster pargeting swallow sparrow carved timber home casement",
        "A little sparrow in relief looks out between leaded casements. Curved braces support the projecting storey above a plum door and a flower box.",
        28,
    ),
    "beck-physic-house": (
        physic,
        "Golden mortar apothecary",
        "apothecary herbalist pharmacy chemist herbs bottle medicine shop mortar pestle stepped gable brick crowsteps",
        "A brass mortar marks a herbalist’s door below a stepped brick gable. A dozen coloured bottles catch the light in the green shop window.",
        25,
    ),
    "beck-clockmaker": (
        clockmaker,
        "Bow window clockmaker",
        "shop clockmaker bow display brick pendulum clock gilded iron bracket sash",
        "A two-faced clock tells the time uphill and down. Five mantel and pendulum clocks follow the curve of the blue shop window.",
        34,
    ),
    "beck-maltings": (
        maltings,
        "Towpath maltings",
        "maltings brewery warehouse brick pantile canal waterfront hoist pulley loading",
        "A tarred sack hoist projects over three loading doors in a brick malt house. Leave space over the towpath for the hook, 4.48 m forward of the centre.",
        29,
    ),
    "beck-sail-loft": (
        sail_loft,
        "Boathouse and sail loft",
        "boathouse workshop sailmaker loft oars quay waterfront rope buoy vane cedar",
        "Sage boards and a copper sailboat vane above wide double doors. Oars dry on one wall and coils of line hang from pegs on the other.",
        32,
    ),
    "beck-lattice-shop": (
        lattice,
        "Diamond pane tailor",
        "tailor shop clothing waistcoat shears leaded glass gable jetty timber",
        "Brass shears hang over a tailor’s corner shop. Two rails of waistcoats sit beneath the jettied rooms and their diamond panes.",
        28,
    ),
    "beck-coach-arch": (
        coach,
        "Saffron coaching house",
        "coaching house passage arch carriage gateway dormers sash plaster",
        "A saffron lodging house straddles a vaulted coach passage with a dormer above each wing. The arch runs along Z with 2.52 m between the stone wheel guards.",
        22,
    ),
    "beck-craft-house": (
        craft,
        "Green pitcher pottery",
        "pottery studio crafts workshop ceramic shop jug pitcher sign dormers",
        "A golden pitcher marks a pottery with sage green joinery, twin gabled dormers and a side window of glazed vessels.",
        29,
    ),
    "beck-river-inn": (
        inn,
        "Sunset quay inn",
        "pub terrace inn awning tavern quay river riverside brick balcony",
        "A blue gable and a red canvas shade overlook a railed terrace. The deck wraps around the right wall, leaving the rear delivery door clear.",
        31,
    ),
    "beck-chimney-house": (
        chimney,
        "Twin stack townhouse",
        "home brick residential chimney bay house townhouse parlour",
        "Paired chimney stacks rise above a slate roof. The brick parlour has a canted bay, a lantern by the plum front door and a climbing vine on the side.",
        26,
    ),
    "beck-flint-shop": (
        flint,
        "Golden quill stationer",
        "flint bookshop shop stationer quill books stone sash",
        "A gilt quill hangs from a knapped flint shop with buff corner stones and bound ledgers in the window.",
        24,
    ),
    "beck-weavers-hall": (
        hall,
        "Weavers’ hall",
        "guildhall hall jetty timber oriel weaving weaver guild leaded glass",
        "A projecting timber storey with curved knees and a three-sided oriel shelters the arched door of the weavers’ hall.",
        32,
    ),
}


def main():
    from town_life import write_model

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", type=Path, required=True)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    unknown = set(args.ids) - PLANS.keys()
    if unknown:
        parser.error("Unknown building " + ", ".join(sorted(unknown)))
    for key in args.ids or PLANS:
        factory, name, tags, description, azimuth = PLANS[key]
        dest = args.o / key
        (dest / "states").mkdir(parents=True, exist_ok=True)
        write_model(factory(False), key, dest / "model.glb")
        write_model(factory(True), key, dest / "states" / "distant.glb")
        data = {
            "id": key,
            "name": name,
            "category": "Buildings",
            "kind": "model",
            "origin": "original",
            "scale": "Metres, Y up.",
            "credit": "Model Kit workshop",
            "license": "CC0-1.0",
            "createdFor": "Model Kit",
            "source": "Model Kit workshop",
            "provenance": "Original procedural building by Codex for Model Kit. Rebuild with builders/models/beck_houses.py. Uses shared Thimblewick and town exterior details.",
            "description": description,
            "tags": list(
                dict.fromkeys(
                    (tags + " beckford building town village architecture stylized low-poly").split()
                )
            ),
            "preview": {"azimuth": azimuth, "elevation": 16},
            "defaultState": "near",
            "states": [
                {"id": "near", "name": "Near", "description": description, "lods": ["distant"]},
                {
                    "id": "distant",
                    "name": "Distant",
                    "description": "A lighter view with painted glazing bars and simplified joinery on the same footprint.",
                },
            ],
        }
        (dest / "metadata.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()

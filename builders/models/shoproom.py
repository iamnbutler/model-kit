"""The single room on the corner. The street is +Z and the floor is at 474 mm.

Keep the open door and raised sash in their original poses. The roof and
sixteen floor panels have separate pivots. The old plan is hipcot.shell().
"""

from itertools import pairwise

import numpy as np
import sixlight
import thimblewick as t
import workshopdoor
from coast import hips
from finishset import clear
from mesh import Mesh, V, X, Y, Z, rot
from revolving import join, split
from scipy.spatial.transform import Rotation
from streets import palette, pot
from thimblewick import BOTH, CUT, DARK, GOLD, HONEY, LINEN, OAK, STONE, TEAL, panel

HALF = 1.464
EDGE = 1.708
FLOOR = 0.474
ROOF = 3.402


class Room(Mesh):
    """Named parts without motion. Only the panes use a transmissive material."""

    def glb(self, name):
        doc, body = split(super().glb(name))
        del doc["animations"]
        glazing = clear("Shop glass", polish=0.087, amount=0.964, thickness=0)
        glazing["doubleSided"] = True
        doc["materials"].append(glazing)
        doc["extensionsUsed"] = sorted(glazing["extensions"])
        for item in doc["meshes"]:
            if item["name"] == "Clear panes":
                item["primitives"][0]["material"] = 1
        return join(doc, body)


def joinery(m, glass, kit, origin, angle=0):
    """Use the kit's actual static pose, preserving the latch and hinge clearance."""
    r = rot(angle)
    for node, pivot, _, _, group in kit.bodies:
        hinge = Rotation.from_quat(node.get("rotation", [0, 0, 0, 1])).as_matrix()
        at = origin + r @ (pivot - hinge @ pivot)
        for name, component in group.items():
            if name in ("Glass", "Six lights"):
                glass.put(component, at, r @ hinge)
            else:
                # The source carries grain and normal maps. Use its vertex colours
                # under a clear coat of paint to match the rest of the street.
                if name == "Burnished brass":
                    if component.faces:
                        handles = Mesh()
                        grip = workshopdoor.GRIP
                        handles.cylinder(grip - 0.081 * Z, grip + 0.081 * Z, 0.015, GOLD, 7)
                        for s in BOTH:
                            handles.box(grip + V(0.053, 0, s * 0.086), (0.147, 0.026, 0.029), GOLD)
                            handles.box(grip + V(0, -0.042, s * 0.033), (0.054, 0.153, 0.013), CUT)
                        m.put(handles, at, r @ hinge)
                    continue
                elif node["name"] == "Inward":
                    shade = (0.753, 0.535, 0.319)
                elif name == "Old enamel":
                    shade = (0.975, 1.175, 1.173)
                else:
                    shade = (0.221, 0.679, 0.657)
                m.put(component, at, r @ hinge, shade=shade)


def pierced(m, left, right, base, head, depth, colour, openings):
    """A wall facing +Z with full-depth reveals between its openings.

    Windows and doors are sorted by their left jamb. A sill at base height
    leaves the floor exposed. Omit the end caps where a corner post fits.
    """

    def block(a, b, low, high, skip):
        if b > a and high > low:
            m.box(
                ((a + b) / 2, (low + high) / 2, -depth / 2),
                (b - a, high - low, depth),
                colour,
                skip=skip,
                tones={"z": "f5d9ac"},
            )

    u = left
    for a, y, b, top in openings:
        assert u <= a < b <= right and base <= y < top <= head
        block(u, a, base, head, "yYxX")
        block(a, b, base, y, "yxX")
        block(a, b, top, head, "YxX")
        for sign, x in ((1, a), (-1, b)):
            m.plane(V(x, (top + y) / 2, -depth / 2), depth, top - y, "bf8c61", sign * X)
        u = b
    block(u, right, base, head, "yYxX")


def base(m, detail):
    # Three stone beds, with the step treads centred on the shop door.
    m.box((0, FLOOR / 2, 0), (3.416, FLOOR, 3.416), STONE, skip="Y")
    m.plane(V(0, 0.447, 0), 3.416, 3.416, DARK, Y)
    for angle in (0, 90, 180, -90):
        wall = Mesh()
        if detail:
            for j in range(3):
                t.course(
                    wall,
                    0,
                    0.079 + j * 0.158,
                    0.039,
                    3.39,
                    0.158,
                    7 + j % 2,
                    ("bda086", "c5a989", "ae8c71", "d0b08d", "be987c"),
                )
        t.elevation(m, wall, angle, EDGE)
    for i, (depth, w) in enumerate(((1.351964 if detail else 1.352, 2.032), (0.946, 1.996), (0.526, 1.958))):
        y = 0.158 * i
        m.box((0.685, y + 0.079, EDGE + depth / 2), (w, 0.158, depth), "d5b28e", skip="z", tones={"Y": "efd29e"})


def facade(m, angle, level):
    wall = Mesh()
    if angle == 0:
        holes = [(-1.252, FLOOR + 0.674, -0.416, FLOOR + 2.204), (0.077, FLOOR, 1.293, FLOOR + 2.368)]
    elif angle == -90:
        holes = [(-0.668, FLOOR + 0.762, 0.668, FLOOR + 2.414)]
    else:
        holes = []
    pierced(wall, -HALF, HALF, FLOOR, ROOF, 0.244, "f2cc8e", holes)
    for s in BOTH:
        wall.box((s * 1.586, 1.938, -0.122), (0.244, 2.928, 0.244), CUT, skip="xXyY")
        if level < 2:
            t.stud(wall, s * 1.586, 3.194, 0.114, 0.047)
    panel(wall, 0, 3.185, 0.082, 3.426, 0.172, 0.14, OAK)
    wall.box((0, 3.33, 0.034), (3.417, 0.144, 0.116), TEAL, skip="zY")
    # Return the wall cap into the next corner for views with the roof lifted.
    wall.face([V(-HALF, ROOF, -0.244), V(HALF, ROOF, -0.244), V(EDGE, ROOF, 0), V(-EDGE, ROOF, 0)], HONEY, Y)
    wall.plane(V(0, ROOF, 0.046), 3.417, 0.092, TEAL, Y)
    if angle == 0:
        for x, top, w in [(0.685, 2.842, 1.346), (-0.834, 2.678, 0.983)]:
            panel(wall, x, top + 0.039, 0.095, w + 0.083, 0.103, 0.151, CUT)
            foot = 1.1 if x < 0 else 0.526
            for s in BOTH:
                panel(wall, x + s * (w / 2 - 0.046), (foot + top) * 0.5, 0.078, 0.092, top - foot, 0.143, TEAL)
        if level < 2:
            panel(wall, -0.834, 1.103, 0.174, 1.064, 0.125, 0.183, CUT)
            lamp = Mesh()
            t.lantern(lamp, -0.177, 2.414, level == 1)
            wall.put(lamp, scale=(0.88, 0.91, 0.965))
    elif angle == -90:
        panel(wall, 0, 1.164, 0.164, 1.675, 0.122, 0.197, CUT)
        panel(wall, 0, 2.936, 0.126, 1.657, 0.126, 0.137, OAK)
        for s in BOTH:
            x = s * 0.962
            t.boards(wall, x, 2.052, 0.086, 0.448, 1.609, TEAL, 4 if not level else 2)
            if level < 2:
                for y in (1.476, 2.575):
                    panel(wall, x, y, 0.11, 0.398, 0.075, 0.038, t.INK)
                    t.stud(wall, x + 0.115 * s, y, 0.129, 0.028)
    elif angle == 90:
        # Keep the inner wall clear for the handle of the open door.
        panel(wall, 0, 1.834, 0.063, 0.146, 2.674, 0.09, CUT)
        for s in BOTH:
            wall.beam((s * 1.423, 0.516, 0.023), (s * 0.071, 1.819, 0.023), 0.143, 0.102, CUT, Z)
            wall.beam((s * 1.425, 3.138, 0.031), (s * 0.076, 1.82, 0.031), 0.135, 0.094, CUT, Z)
        # A jug in gold leaf. Cut the handle out of the silhouette.
        for z, r, c in [(0.109, 0.588, GOLD), (0.128, 0.516, TEAL)]:
            wall.box((0, 1.819, z - 0.031), (r * 1.414, r * 1.414, 0.062), c, R=rot(45, Z), skip="z")

        def enamel(points, col):
            wall.face(points, col, Z)
            for p, q in pairwise(points + points[:1]):
                wall.face([p, q, q - Z * 0.053, p - Z * 0.053], col, V(q[1] - p[1], p[0] - q[0], 0))

        for (y, w), (v, u) in pairwise(
            [(1.558, 0.112), (1.724, 0.202), (1.853, 0.17), (1.974, 0.082), (2.064, 0.118)]
        ):
            p, q, r, s = V(-w, y, 0.156), V(w, y, 0.156), V(u, v, 0.156), V(-u, v, 0.156)
            wall.face([p, q, r, s], LINEN, Z)
            for x, h in ((p, s), (r, q)):
                wall.face([x, h, h - Z * 0.034, x - Z * 0.034], LINEN, (x + h) * X)
            if y == 1.558:
                wall.face([p, q, q - Z * 0.034, p - Z * 0.034], LINEN, -Y)
            if v == 2.064:
                wall.face([r, s, s - Z * 0.034, r - Z * 0.034], LINEN, Y)
        for i in range(6):
            a, b = (i * np.pi / 6, (i + 1) * np.pi / 6)
            enamel(
                [
                    V(0.094 + r * np.sin(q), 1.892 + r * np.cos(q), 0.174)
                    for q, r in ((a, 0.091), (b, 0.091), (b, 0.142), (a, 0.142))
                ],
                GOLD,
            )
    else:
        window = Mesh()
        t.window(window, 0, 1.96, 1.39, 1.413, TEAL, level > 0)
        wall.put(window, scale=(1, 1, 0.73))
        if level < 2:
            flowers = Mesh()
            t.flowerbox(flowers, 0, 0.948, 1.318, level > 0)
            wall.put(flowers, Y * 0.052, scale=(1, 1, 0.487))
    if not angle:
        panel(wall, -0.846, 0.516, 0.097, 1.735, 0.084, 0.111, OAK)
        panel(wall, 1.536, 0.516, 0.097, 0.357, 0.084, 0.111, OAK)
    else:
        panel(wall, 0, 0.516, 0.116, 3.429, 0.084, 0.136, OAK)
    t.elevation(m, wall, angle, EDGE)


def shelves(m, far):
    """A dresser on the inner back wall is visible from both entrances."""
    m.box((0, 1.758, -1.437), (2.216, 2.428, 0.126), DARK)
    for y in (0.937, 1.52, 2.103, 2.686):
        m.box((0, y, -1.202), (2.308, 0.101, 0.418), CUT)
    for s in BOTH:
        m.box((s * 1.103, 1.731, -1.197), (0.128, 2.526, 0.421), OAK)
    for i, c in enumerate((t.RED, "47818d", "eeb04e")):
        for j in range(3):
            pot(
                m,
                V((j - 1) * 0.627, 0.986 + i * 0.583, -1.194),
                (0.37, 0.439, 0.338)[(i + j) % 3],
                0.156,
                c,
                far,
                LINEN,
            )


def build(level=0):
    m = Room(ao=0.128)
    base(m, level == 0)
    for angle in (0, 90, 180, -90):
        facade(m, angle, level)
    glass = Mesh()
    grade = min(2, level + 1)
    joinery(m, glass, workshopdoor.front(grade, "open"), V(0.685, FLOOR, EDGE - 0.125))
    joinery(m, glass, workshopdoor.sidelight(grade), V(-0.834, FLOOR + 0.674, EDGE - 0.125))
    joinery(m, glass, sixlight.sash(grade, "open"), V(-EDGE + 0.122, FLOOR + 0.762, 0), 90)
    if level < 2:
        shelves(m, level == 1)
    else:
        # Retain the dresser silhouette through the open door across the street.
        m.box((0, 1.758, -1.299), (2.308, 2.428, 0.331), CUT)
        for i, c in enumerate((t.RED, "47818d", "eeb04e")):
            y = 0.986 + i * 0.583
            m.plane(V(0, y + 0.237, -1.119), 2.052, 0.489, DARK)
            for u in (-0.627, 0, 0.627):
                m.plane(V(u, y + 0.172, -1.106), 0.268, 0.35, c)
    m.joint(len(m.faces), "Clear panes", V(0, FLOOR, 0), [])
    m.put(glass)
    if level:
        m.joint(len(m.faces), "Floor", V(0, FLOOR, 0), [])
        m.box((0, FLOOR - 0.009, 0), (2.928, 0.018, 2.928), HONEY)
    else:
        for j in range(4):
            for k in range(4):
                p = V((k - 1.5) * 0.732, FLOOR, (j - 1.5) * 0.732)
                m.joint(len(m.faces), f"Oak panel {4 * j + k + 1:02}", p, [])
                for i in range(4):
                    c = ("a65f3b", "b16b3c", "935738", "995331", "b76334")[(i + j + k * 3) % 5]
                    m.box(p + V(0, -0.009, (i - 1.5) * 0.183), (0.728, 0.018, 0.18), c, skip="y")
    m.joint(len(m.faces), "Hipped roof", V(0, ROOF, 0), [])
    hips(m, 1.9, 1.9, ROOF + 0.178, 4.751, 0, palette("c84c25"), (5, 4, 3)[level], level > 0)
    return m

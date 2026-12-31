"""Trees, ivy, toadstools and stones around the witch's hut. All lengths in metres.

The crowns use the painted leaves in forestbrush.py with narrow violet and moss
palettes, so a group reads as one quiet mass behind a house.
"""

from functools import partial
from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from forestbrush import cloud, paint, roots, timber
from mesh import Mesh, O, V, X, Y, Z, basis, blend, mix, rot, tint, unit
from softform import catmull, soften
from thimblewick import BOTH
from wildleaf import radial

BARK, KNOT, INKY = "6d4c58", "8d6673", "2b1b30"
VIOLET = ("3a2857", "63438c", "9166b8", "cfa3e4")
MOSS = ("1f4038", "3b6a40", "6f9c3e", "b9d35c")
# Crowns stay within a narrow range so a wood reads as one quiet mass.
VIOLET_LEAF = ("45325f", "573f79", "694d8e", "8263a6")
MOSS_LEAF = ("24443b", "2f5542", "3d6846", "567f4c")
PLUM, LILAC, BREW, LIME_GLOW = "5b3b74", "b48ad0", "7fd13c", "d6f783"
ROCK = ("6f6780", "7d748c", "655d77", "89809a")

# Emission added to the vertex colours of a glowing part.
GLOW = {
    "amber": (0.52, 0.24, 0.035),
    "brew": (0.2, 0.46, 0.05),
    "violet": (0.1, 0.03, 0.2),
    "pool": (0.02, 0.07, 0.01),
}


class Lit(Mesh):
    """A kit mesh with separate glowing or moving parts, each on its own node."""

    clip = "Movement"

    def __init__(self, clip=None, soft=0, **kw):
        kw.setdefault("ao", 0.15)
        super().__init__(**kw)
        self.soft = soft
        self.lights = {}
        self.clip = clip or self.clip

    def part(self, label, other, glow=None, pivot=O, keys=None):
        self.joint(len(self.faces), label, V(*pivot), keys or [])
        self.put(other)
        if glow:
            self.lights[label] = glow
        return self

    def glb(self, name):
        from revolving import join, split

        if self.soft:
            soften(self, self.soft)
        data = super().glb(name)
        if not self.joints:
            return data
        doc, body = split(data)
        if not doc["animations"][0]["channels"]:
            del doc["animations"]
        else:
            clip = doc["animations"][0]
            clip["name"] = self.clip
            # Rest on the first frame, so a still shows the same pose.
            for channel in clip["channels"]:
                key = doc["accessors"][clip["samplers"][channel["sampler"]]["output"]]
                start = doc["bufferViews"][key["bufferView"]]["byteOffset"]
                first = np.frombuffer(body, "<f4", {"VEC3": 3, "VEC4": 4}[key["type"]], start)
                doc["nodes"][channel["target"]["node"]][channel["target"]["path"]] = [round(float(v), 6) for v in first]
        made = {}
        for mesh in doc["meshes"]:
            glow = self.lights.get(mesh["name"])
            if not glow:
                continue
            if glow not in made:
                made[glow] = len(doc["materials"])
                lamp = {k: v for k, v in doc["materials"][0].items()}
                lamp.update(name=glow.capitalize() + " glow", emissiveFactor=list(GLOW[glow]))
                doc["materials"].append(lamp)
            mesh["primitives"][0]["material"] = made[glow]
        return join(doc, body)


def sway(period, yaw=0, pitch=0, roll=0, phase=0, n=16):
    return [
        (period * i / n, *(a * sin(tau * i / n + phase) for a in (yaw, pitch, roll))) for i in range(n + 1)
    ]


def curl(start, out, reach, coil, turns=1.35, up=Y, n=15, droop=0.0):
    """A limb that runs out and winds up at its tip. The coil lies in the plane of out and up."""
    out, up = unit(V(*out)), unit(V(*up))
    up = unit(up - out * (up @ out))
    start = V(*start)
    neck = start + out * reach
    pts = [start, mix(start, neck, 0.5) - up * droop * reach, neck]
    hub = neck + up * coil
    for i in range(1, n + 1):
        t = i / n
        a = turns * tau * t
        r = coil * (1 - 0.8 * t)
        pts.append(hub + (out * sin(a) - up * cos(a)) * r)
    return pts


def limb(m, path, thick, tip, c, sides=6, grain=True):
    n = len(path)
    radii = [thick + (tip - thick) * (i / (n - 1)) ** 0.72 for i in range(n)]
    timber(m, path, radii, c, sides, grain=grain)


def cast(m):
    """Distance query along -Z, for seating a carved face on bark or a pumpkin."""
    tri = np.array([[p[0], p[i], p[i + 1]] for p, *_ in m.faces for i in range(1, len(p) - 1)])
    scene = EmbreeScene()
    owner = TriangleMesh(scene, np.ascontiguousarray(tri, dtype="f"))

    def surface(points, lift=0.0, reach=6.0):
        p = np.array([(x, y, reach) for x, y in points], dtype="f")
        d = np.repeat([[0, 0, -1]], len(p), axis=0).astype("f")
        far = scene.run(p, d, query="DISTANCE")
        if far.max() > 50:
            raise ValueError("The carving runs past the edge")
        return [V(x, y, reach - f + lift) for (x, y), f in zip(points, far)]

    surface.owner = owner
    return surface


def dense(points, step=0.075):
    """Subdivide an outline so it follows the facets beneath it."""
    out = []
    for a, b in pairwise([*points, points[0]]):
        a, b = np.array(a, float), np.array(b, float)
        k = max(1, round(np.linalg.norm(b - a) / step))
        out.extend(a + (b - a) * i / k for i in range(k))
    return out


def drips(m, path, rng, count, size=0.34, colours=MOSS):
    """Beards of moss hung along the underside of a limb."""
    path = np.array(path)
    for i in range(count):
        t = (i + rng.uniform(0.2, 0.8)) / count * (len(path) - 1)
        k = min(int(t), len(path) - 2)
        p = mix(path[k], path[k + 1], t - k)
        w = size * rng.uniform(0.24, 0.38)
        h = size * rng.uniform(0.7, 1.5)
        d = unit(path[k + 1] - path[k]) * V(1, 0, 1)
        d = unit(d) if np.linalg.norm(d) > 0.2 else X
        side = V(-d[2], 0, d[0])
        c = rng.choice(colours[1:])
        tip = p - Y * h + side * rng.uniform(-0.03, 0.03)
        knee = p - Y * h * 0.45
        for s in BOTH:
            m.face([p - d * w, p + d * w, knee + d * w * 0.7 + side * s * 0.035], c, side * s)
            m.face([p - d * w, knee + d * w * 0.7 + side * s * 0.035, tip], tint(c, 0.86), side * s)
            m.face([p - d * w, tip, knee - d * w * 0.8 + side * s * 0.03], tint(c, 1.12), side * s)


def shelf(m, at, out, r, c="b48ad0", under="efe0d0"):
    """A bracket fungus. The flat side meets the bark."""
    out = unit(V(*out))
    side = V(-out[2], 0, out[0])
    at = V(*at)
    n = 6
    rim = [at + (out * sin(pi * i / n) + side * cos(pi * i / n)) * r - Y * r * 0.16 for i in range(n + 1)]
    top = at + Y * r * 0.3 + out * r * 0.12
    foot = at - Y * r * 0.44
    for i, (a, b) in enumerate(pairwise(rim)):
        m.face([a, b, top], [tint(c, 1.22), tint(c, 1.22), tint(c, 0.82)], Y)
        m.face([a, b, foot], under, -Y)


def tree(palette, bark=BARK, look="oak"):
    return Lit(rough=0.91, both=bool(palette), cut=bool(palette), paint=paint(look, palette))


def crown(m, centre, r, rng, sprays=12, flat=0.62, strength=None):
    cloud(
        m,
        V(*centre),
        V(1, flat, 1) * r,
        rng,
        strength=strength or rng.uniform(0.9, 1.12),
        sprays=sprays,
    )


HOLLOW = [
    (0, 0, 0, 0.7),
    (-0.08, 0.6, 0.02, 0.58),
    (-0.18, 1.34, 0.04, 0.5),
    (-0.1, 2.1, 0.0, 0.45),
    (0.18, 2.76, -0.1, 0.36),
    (0.42, 3.36, -0.16, 0.27),
    (0.3, 3.98, -0.1, 0.18),
    (-0.08, 4.5, 0.02, 0.12),
]


def hollow_tree(state="violet"):
    """A stout old tree. The trunk has opened in one tall, dark hollow on +Z."""
    palette = {"violet": VIOLET_LEAF, "moss": MOSS_LEAF}.get(state)
    m = tree(palette)
    rng = Random(31)
    points = [V(*p[:3]) for p in HOLLOW]
    radii = [p[3] for p in HOLLOW]
    timber(m, points, radii, BARK, 11)
    skin = cast(m)
    roots(m, 0.64, BARK, Random(8))
    # The opening narrows upwards. Healed bark rolls in around it.
    lip = [(-0.2, 0.34), (-0.23, 0.62), (-0.24, 0.92), (-0.2, 1.2), (-0.12, 1.42), (-0.03, 1.52), (0.04, 1.4), (0.08, 1.16), (0.1, 0.88), (0.09, 0.6), (0.05, 0.36), (-0.08, 0.28)]
    # Sit it above the root flare, where it shows from the path.
    lip = [(x * 0.92 - 0.06, 0.94 + y * 0.72) for x, y in lip]
    ring = [np.array(p) for p in dense(lip, 0.12)]
    mid = np.array([-0.13, 1.56])
    outer = skin(ring, 0.012)
    inner = skin([mid + (p - mid) * 0.72 for p in ring], 0.012)
    core = skin([mid], 0.012)[0]
    for i in range(len(ring)):
        k = (i + 1) % len(ring)
        for tri, tones in (([outer[i], outer[k], inner[k]], ("4a3140", "4a3140", "2a1b2d")), ([outer[i], inner[k], inner[i]], ("4a3140", "2a1b2d", "2a1b2d")), ([inner[i], inner[k], core], ("2a1b2d", "2a1b2d", "1d1322"))):
            if np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) > 1e-7:
                m.face(tri, list(tones), Z)
    m.pipe(outer, [0.055 + 0.018 * sin(i * 1.3) for i in range(len(outer))], tint(BARK, 1.1), 6, closed=True, smooth=False)

    crowns = []
    for k, out, reach, coil, up in [
        (3, V(-1, 0.4, 0.22), 0.98, 0.27, Y),
        (4, V(1, 0.24, 0.3), 1.12, 0.3, Y),
        (5, V(-0.7, 0.62, -0.5), 0.9, 0.23, Y),
        (5, V(0.9, 0.52, -0.42), 0.92, 0.24, Y),
        (6, V(-0.25, 0.7, 0.75), 0.6, 0.2, Y),
    ]:
        path = curl(points[k], out, reach + radii[k], coil, 1.25, up, 11, 0.06)
        limb(m, path, radii[k] * 0.52, 0.035, BARK, 6)
        crowns.append(path)
    limb(m, curl(points[-1] - Y * 0.05, V(-0.55, 1, 0.1), 0.34, 0.24, 1.3, -X, 11), 0.115, 0.03, BARK, 6)
    if palette:
        for path, r, dy in zip(crowns, (0.86, 0.92, 0.88, 0.94, 0.72), (0.5, 0.54, 0.44, 0.38, 0.42)):
            hub = mix(path[1], path[2], 0.66)
            crown(m, hub + V(0, dy + 0.12, -0.16), r, rng)
        crown(m, (-0.06, 5.0, -0.12), 1.02, rng, 15, 0.7)
        crown(m, (0.46, 4.42, -0.56), 0.92, rng)
    else:
        for path in crowns[:4]:
            twig = curl(path[1], unit(path[2] - path[0]) + Y * 0.9, 0.3, 0.1, 1.1, Y, 7)
            limb(m, twig, 0.05, 0.018, BARK, 4, False)
    drips(m, crowns[0][:3], Random(4), 4, 0.34)
    drips(m, crowns[1][:3], Random(5), 4, 0.38)
    for i, (x, z, r) in enumerate(((-0.42, 0.66, 0.17), (0.3, 0.68, 0.14), (0.62, 0.4, 0.12))):
        mossy(m, V(x, 0, z), r, i)
    return m


def ivy(m, stems, seed=1, size=0.13, step=0.085, spread=0.1, out=Z):
    """Flat, overlapping leaves on fine stems. out faces away from the wall or post."""
    rng = Random(seed)
    out = unit(V(*out))
    for path in stems:
        path = catmull(path, 3)
        m.pipe(path, np.linspace(0.013, 0.006, len(path)), "5b4438", 3, smooth=False, caps=False)
        gaps = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        d, k = 0.02, 0
        while d < gaps[-1]:
            at = V(*(np.interp(d, gaps, path[:, i]) for i in range(3)))
            f = d / gaps[-1]
            along = unit(path[min(int(f * (len(path) - 1)) + 1, len(path) - 1)] - path[int(f * (len(path) - 1))])
            side = unit(np.cross(out, along)) * (-1) ** k
            # Leaves hang away from the stem and get smaller towards its tip.
            r = size * (1.12 - 0.5 * f) * rng.uniform(0.82, 1.16)
            hang = unit(side * rng.uniform(0.5, 1.0) - Y * rng.uniform(0.35, 1.0))
            root = at + side * rng.uniform(0.0, spread) * (1 - 0.6 * f) + out * (0.014 + 0.012 * (k % 3))
            face = unit(out + side * rng.uniform(-0.1, 0.3) + Y * rng.uniform(0.0, 0.35))
            hang = unit(hang - face * (hang @ face))
            wide = np.cross(face, hang)
            c = blend(rng.choice(("2f5a3e", "3a6844", "47784a")), "5b8a50", rng.uniform(0, 0.5))
            fold = root + hang * r * 0.42 + face * r * 0.05
            for s in BOTH:
                rim = [root, root - hang * r * 0.06 + s * wide * r * 0.36, root + hang * r * 0.42 + s * wide * r * 0.44, root + hang * r]
                for a, b in pairwise(rim):
                    m.face([a, b, fold], tint(c, 1.07 if s > 0 else 0.92), face)
            d += step * rng.uniform(0.75, 1.3)
            k += 1


CROOK = [
    (0, 0, 0, 0.36),
    (0.12, 0.6, 0.03, 0.26),
    (0.02, 1.35, 0.06, 0.215),
    (-0.3, 2.1, 0.02, 0.19),
    (-0.36, 2.9, -0.06, 0.165),
    (-0.06, 3.66, -0.04, 0.142),
    (0.5, 4.24, 0.0, 0.12),
]


def crook():
    points = [V(*p[:3]) for p in CROOK]
    return points, curl(points[-1], (0.86, 0.36, 0.08), 0.36, 0.52, 1.52, -Y, 20)[1:]


def hook():
    """The underside of the big curl, where a lantern hangs."""
    return min(crook()[1], key=lambda p: p[1]) - Y * 0.05


def crooked(state="mossy"):
    """A thin trunk that bows over and winds up at the top. Its hook takes a lantern."""
    m = Lit(rough=0.91, paint=paint("oak", None))
    rng = Random(77)
    spine = CROOK
    points, top = crook()
    radii = [p[3] for p in spine] + list(np.linspace(0.108, 0.026, len(top)))
    timber(m, points + top, radii, BARK, 8)
    roots(m, 0.34, BARK, Random(3))
    arms = [
        (2, (-0.95, 0.42, 0.3), 0.66, 0.17, Y),
        (3, (0.92, 0.3, 0.32), 0.74, 0.2, Y),
        (4, (-0.94, 0.34, -0.22), 0.66, 0.19, Y),
        (5, (-0.7, 0.8, 0.26), 0.44, 0.14, Y),
        (5, (0.5, 0.3, -0.8), 0.5, 0.15, Y),
    ]
    for k, out, reach, coil, up in arms:
        path = curl(points[k], out, reach, coil, 1.3, up, 10, 0.05)
        limb(m, path, radii[k] * 0.5, 0.022, BARK, 5)
        if state == "mossy":
            drips(m, path[:3], rng, 3, 0.3)
    if state == "mossy":
        drips(m, (points + top)[6:14], rng, 6, 0.4)
        for y, a, r in ((0.94, 0.5, 0.17), (1.12, 0.9, 0.12), (1.62, 2.4, 0.15)):
            p = V(np.interp(y, [q[1] for q in spine], [q[0] for q in spine]), y, 0.04)
            shelf(m, p + radial(a) * 0.19, radial(a), r)
    return m


GLOAM = [
    (0, 0, 0, 0.42),
    (0.1, 0.7, 0.03, 0.31),
    (-0.08, 1.46, -0.02, 0.26),
    (-0.22, 2.2, 0.04, 0.21),
    (0.02, 2.95, 0.02, 0.15),
    (0.2, 3.6, -0.04, 0.09),
]


def gloaming(palette, far=False):
    """A bowed forest tree with layered, uneven crowns."""
    m = tree(palette)
    rng = Random(19)
    points = [V(*p[:3]) for p in GLOAM]
    radii = [p[3] for p in GLOAM]
    timber(m, points, radii, BARK, 6 if far else 9)
    roots(m, 0.4, BARK, Random(12), far)
    for k, end, r in [
        (2, (-1.15, 2.15, 0.44), 0.7),
        (2, (1.1, 2.46, 0.34), 0.74),
        (3, (-0.86, 3.12, -0.56), 0.8),
        (3, (0.62, 3.14, -0.74), 0.76),
        (4, (-0.7, 3.62, 0.5), 0.72),
        (4, (0.86, 3.66, 0.36), 0.78),
        (5, (0.12, 4.42, -0.04), 0.88),
    ]:
        end = V(*end)
        elbow = mix(points[k], end, 0.55) - Y * 0.12
        limb(m, [points[k], elbow, end], radii[k] * 0.5, 0.05, BARK, 4 if far else 5, not far)
        lift = end + Y * r * 0.18
        cloud(m, lift, V(1, 0.6, 1) * r, rng, strength=rng.uniform(0.88, 1.13), far=far, sprays=13)
    if not far:
        limb(m, curl(points[1], (0.9, 0.5, 0.5), 0.42, 0.14, 1.2, Y, 9), 0.09, 0.022, BARK, 5)
        limb(m, curl(points[2], (-0.7, 0.32, 0.75), 0.5, 0.13, 1.2, Y, 9), 0.08, 0.022, BARK, 5)
        drips(m, [points[2], V(-1.15, 2.0, 0.44)], Random(2), 3, 0.34)
        drips(m, [points[2], V(1.1, 2.3, 0.34)], Random(6), 3, 0.34)
    return m


def toadstool(m, light, at, h, r, lean, cap, spots, glow_under, bell=0.62):
    at = V(*at)
    top = at + V(lean[0], h, lean[1])
    stem = [at, mix(at, top, 0.3) + V(lean[1], 0, -lean[0]) * 0.1, mix(at, top, 0.62) + V(lean[1], 0, -lean[0]) * 0.16, top]
    m.pipe(stem, [r * 0.3, r * 0.22, r * 0.18, r * 0.17], ["d8c7b4", "efe3d2", "f4eadb", "e6d6c6"], 9, smooth=False)
    axis = unit(V(lean[0] * 0.9, h, lean[1] * 0.9))
    B = basis(axis)
    # A torn skirt sits below the cap.
    if r > 0.13:
        m.lathe(mix(at, top, 0.7), [(r * 0.19, 0, "f4eadb"), (r * 0.33, -r * 0.13, "e9dcca"), (r * 0.31, -r * 0.15, "cfbfae"), (r * 0.18, -r * 0.05, "cfbfae")], 10, "f4eadb", axis=axis, caps=False)
    rows = []
    for a in np.linspace(-0.12, 1.5, 7):
        t = max(0.0, a) / 1.5
        rows.append((r * max(cos(a), 0.05) ** 0.86, r * bell * 1.06 * sin(a), blend(tint(cap, 1.5), cap, min(1, t * 4)) if t < 0.25 else blend(cap, tint(cap, 0.78), (t - 0.25) * 1.3)))
    m.lathe(top, rows, 16, cap, axis=axis, caps=(False, True))
    m.lathe(top, [(r * 0.93, -r * 0.1, tint(glow_under, 0.7)), (r * cos(0.12), -r * bell * 0.127, tint(cap, 1.3))], 16, cap, axis=axis, caps=False)
    light.lathe(top - axis * r * 0.05, [(r * 0.16, -r * 0.03, tint(glow_under, 0.6)), (r * 0.94, -r * 0.055, glow_under)], 16, glow_under, axis=-axis, caps=False)
    for i in range(10):
        a = i * tau / 10
        d = B @ V(cos(a), sin(a), 0)
        w = np.cross(axis, d) * r * 0.012
        root, rim = top - axis * r * 0.085 + d * r * 0.18, top - axis * r * 0.115 + d * r * 0.9
        light.face([root - w, root + w, rim + w * 2, rim - w * 2], tint(glow_under, 0.72), -axis)
    for i in range(8):
        a = i * 2.4 + h * 9
        lat = (0.3, 0.62, 0.92, 1.24)[i % 4]
        size = r * (0.12, 0.1, 0.085, 0.07)[i % 4] * (0.8 + 0.4 * ((i * 7) % 5) / 4)
        q, y = max(cos(lat), 0.05) ** 0.86, bell * 1.06 * sin(lat)
        n = unit(B @ V(cos(a) * cos(lat) * bell, sin(a) * cos(lat) * bell, sin(lat)))
        p = top + B @ V(cos(a) * r * q, sin(a) * r * q, r * y)
        m.lathe(p - n * r * 0.012, [(size, 0, tint(spots, 0.88)), (size * 0.68, r * 0.045, spots)], 7, spots, axis=n, caps=(False, True))


def toadstools(state="violet"):
    """Five caps in a ring of moss. The gills glow."""
    cap, spots, under, glow = {
        "violet": ("6b4592", "dcc6e6", "bdf06a", "brew"),
        "green": ("4f7a37", "dfe9b4", "d9a4f7", "violet"),
    }[state]
    m, light = Lit(soft=50, ao=0.08), Mesh()
    for at, h, r, lean in [
        ((0.0, 0, 0.0), 0.44, 0.2, (0.03, -0.01)),
        ((0.21, 0, 0.09), 0.27, 0.135, (0.06, 0.03)),
        ((-0.19, 0, 0.1), 0.2, 0.115, (-0.05, 0.03)),
        ((0.06, 0, 0.24), 0.12, 0.076, (0.01, 0.03)),
        ((-0.1, 0, -0.17), 0.31, 0.12, (-0.05, -0.05)),
    ]:
        toadstool(m, light, at, h, r, lean, cap, spots, under)
    for i in range(9):
        a = i * 2.4
        q = 0.07 + 0.026 * i
        mossy(m, V(cos(a) * q, 0, sin(a) * q), 0.058 + 0.013 * (i % 3), i)
    m.part("Glowing gills", light, glow)
    return m


def mossy(m, at, r, i, colours=MOSS):
    c = tint(colours[1 + i % 2], (1.0, 0.9, 1.12)[i % 3])
    m.lathe(at, [(r, 0, tint(c, 0.8)), (r * 0.8, r * 0.3, c), (r * 0.3, r * 0.5, tint(c, 1.16))], 6, c, phase=i, caps=(False, True))


def boulder(m, at, size, seed, colours=ROCK, n=7):
    rng = Random(seed)
    part = Mesh()
    rows = []
    for y, r in ((0, 0.9), (0.34, 1.0), (0.74, 0.78), (1.0, 0.4)):
        rows.append(
            [
                V(cos(j * tau / n) * r * rng.uniform(0.86, 1.1), y * rng.uniform(0.94, 1.05), sin(j * tau / n) * r * rng.uniform(0.86, 1.1))
                for j in range(n)
            ]
        )
    for i, (lo, hi) in enumerate(pairwise(rows)):
        for j in range(n):
            k = (j + 1) % n
            c = tint(colours[(i + j * 2 + seed) % len(colours)], 0.86 + 0.11 * i)
            mid = lo[j] + hi[k]
            for f in ([lo[j], lo[k], hi[k]], [lo[j], hi[k], hi[j]]):
                part.face(f, c, mid * V(1, 0.4, 1))
    top = sum(rows[-1]) / n + Y * 0.04
    for a, b in pairwise(rows[-1] + rows[-1][:1]):
        part.face([a, b, top], tint(colours[seed % len(colours)], 1.2), Y)
    m.put(part, V(*at), rot(seed * 47), V(*size) if np.ndim(size) else size)


RUNES = [
    [[(-0.5, -1), (-0.5, 1)], [(-0.5, 1), (0.5, 0.45), (-0.5, 0)]],
    [[(0, -1), (0, 1)], [(-0.6, 0.45), (0, 1), (0.6, 0.45)]],
    [[(-0.55, -1), (-0.55, 1)], [(0.55, -1), (0.55, 1)], [(-0.55, 0.45), (0.55, -0.35)]],
]


def runestone(state="moon"):
    """A leaning slab with a cut sign that holds a faint light."""
    m, light = Lit(ao=0.16), Mesh()
    face = Mesh()
    outline = [(-0.42, 0), (-0.46, 0.62), (-0.36, 1.24), (-0.1, 1.55), (0.2, 1.48), (0.4, 1.12), (0.46, 0.5), (0.4, 0)]
    thick = 0.17
    for s in BOTH:
        inset = [V(x * 0.89, y * 0.965 + 0.012, s * thick) for x, y in outline]
        rim = [V(x, y, s * thick * 0.55) for x, y in outline]
        hub = V(0, 0.72, s * thick)
        for i in range(len(outline) - 1):
            face.face([hub, inset[i], inset[i + 1]], tint(ROCK[i % 4], 1.05), s * Z)
        face.face([hub, inset[-1], inset[0]], ROCK[0], s * Z)
        for i, (a, b) in enumerate(pairwise(range(len(outline)))):
            face.face([inset[a], inset[b], rim[b], rim[a]], tint(ROCK[(i + 1) % 4], 1.2), V(sum(outline[a]) * 0 + outline[a][0] + outline[b][0], outline[a][1] + outline[b][1] - 1.3, s * 0.5))
    for i, (a, b) in enumerate(pairwise(outline)):
        p = [V(*a, -thick * 0.55), V(*b, -thick * 0.55), V(*b, thick * 0.55), V(*a, thick * 0.55)]
        face.face(p, tint(ROCK[i % 4], 0.92), V(a[0] + b[0], a[1] + b[1] - 1.3, 0))
    # Worn cracks with a pale lower lip.
    for path in ([(-0.38, 0.86), (-0.27, 0.8), (-0.24, 0.68), (-0.14, 0.62)], [(0.36, 0.62), (0.27, 0.66), (0.22, 0.6)], [(0.16, 1.44), (0.12, 1.34), (0.17, 1.27)], [(-0.3, 0.2), (-0.2, 0.26), (-0.17, 0.36)]):
        for k, (a, b) in enumerate(pairwise(path)):
            w = 0.011 - 0.003 * k
            face.beam(V(*a, thick + 0.001), V(*b, thick + 0.001), w * 1.5, 0.006, "4d465e", Z)
            face.beam(V(a[0], a[1] - w, thick + 0.001), V(b[0], b[1] - w, thick + 0.001), w * 0.7, 0.006, "a59cb8", Z)
    for x, y, q in ((-0.13, 1.5, 0.1), (0.02, 1.53, 0.12), (0.19, 1.46, 0.09), (0.33, 1.25, 0.07)):
        for z in (-0.05, 0.07):
            mossy(face, V(x, y - 0.03, z), q, int(x * 50 + z * 90))
    if state == "moon":
        # Two arcs meet in sharp horns, opening to the right.
        n = 17
        horn = 0.74
        turn = np.linspace(horn, tau - horn, n)
        outer = [V(0.2 * cos(a), 0.98 + 0.2 * sin(a), 0) for a in turn]
        gap, half = 0.2 * cos(horn), 0.2 * sin(horn)
        hub = gap - 0.045
        reach = np.arctan2(half, gap - hub)
        size = np.hypot(half, gap - hub)
        hollow = [V(hub + size * cos(a), 0.98 + size * sin(a), 0) for a in np.linspace(reach, tau - reach, n)]
        z = Z * (thick + 0.012)
        for i in range(n - 1):
            for tri in ([outer[i], outer[i + 1], hollow[i + 1]], [outer[i], hollow[i + 1], hollow[i]]):
                if np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) > 1e-7:
                    light.face([p + z for p in tri], "c8f582", Z)
        spots = [(-0.17, 0.52), (0, 0.44), (0.17, 0.52)]
        for x, y in spots:
            light.box((x, y, thick), (0.075, 0.075, 0.024), "a6e85c", R=rot(45, Z), skip="z")
    else:
        for i, sign in enumerate(RUNES if state == "runes" else RUNES[:1]):
            for line in sign:
                for a, b in pairwise(line):
                    at = V(0, 1.2 - i * 0.37, thick)
                    light.beam(at + V(a[0] * 0.15, a[1] * 0.13, 0), at + V(b[0] * 0.15, b[1] * 0.13, 0), 0.034, 0.024, "b9f06e", Z)
    lean = rot(-5, Z) @ rot(-6, X)
    # Bed the leaning foot level with the turf.
    slab = Mesh().put(face, -Y * 0.03, lean)
    for p, *_ in slab.faces:
        p[:, 1] = np.maximum(p[:, 1], 0)
    m.put(slab)
    glow = Mesh().put(light, -Y * 0.03, lean)
    for i, (x, z, r) in enumerate([(-0.44, 0.17, 0.12), (0.42, 0.14, 0.14), (0.14, 0.26, 0.09), (-0.16, -0.24, 0.12), (0.4, -0.12, 0.1)]):
        mossy(m, V(x, 0, z), r, i)
    boulder(m, (0.5, 0, 0.02), 0.16, 3, n=6)
    m.part("Cut sign", glow, "brew")
    return m


def bramble_leaf(m, at, d, up, r, c):
    """A folded leaflet with a serrated edge and a pale rib."""
    d = unit(d)
    side = unit(np.cross(d, up))
    up = np.cross(side, d)
    edge = [(0.0, 0.0), (0.2, 0.27), (0.3, 0.25), (0.46, 0.38), (0.56, 0.31), (0.72, 0.27), (0.78, 0.18), (1.0, 0.0)]
    spine = [at + d * r * u - up * r * 0.2 * u * u for u in (0.0, 0.33, 0.68, 1.0)]
    for s in BOTH:
        rim = [at + d * r * u + side * s * r * v + up * r * (0.3 * v - 0.2 * u * u) for u, v in edge]
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)):
            k, q = min(3, round(edge[a][0] * 3)), min(3, round(edge[b][0] * 3))
            for tri in ([rim[a], rim[b], spine[q]], [rim[a], spine[q], spine[k]]):
                if np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) > 1e-9:
                    edge_tone, rib = tint(c, 0.88 if s < 0 else 1.0), tint(c, 1.32)
                    m.face(tri, [rib if any(p is x for x in spine) else edge_tone for p in tri], up)


def berry(m, at, r, c):
    """A cluster of round drupelets."""
    for i in range(7):
        y = 1 - 2 * (i + 0.5) / 7
        n = radial(i * 2.4) * (1 - y * y) ** 0.5 + Y * y
        p = at + n * r * 0.62
        m.lathe(p, [(r * 0.52, -r * 0.1, c), (r * 0.3, r * 0.34, tint(c, 1.45))], 6, c, axis=n, caps=(False, True))


def brambles():
    """A low mound of arching runners with folded leaves and plum berries."""
    m = Lit(ao=0.16, both=True, soft=52)
    rng = Random(9)
    for i in range(12):
        a = i * 2.4 + rng.uniform(-0.2, 0.2)
        out, reach, high = radial(a), rng.uniform(0.3, 0.56), rng.uniform(0.2, 0.42)
        root = radial(a + 0.6) * rng.uniform(0.0, 0.09)
        twist = radial(a + pi / 2) * rng.uniform(-0.14, 0.14)
        path = [root, root + out * reach * 0.22 + Y * high * 0.78, root + out * reach * 0.6 + twist * 0.6 + Y * high, root + out * reach * 0.95 + twist + Y * high * 0.62, root + out * reach * 1.1 + twist * 1.2 + Y * high * 0.2]
        if i % 3 == 0:
            # Every third runner finishes in a curl above the leaves.
            path = curl(root, out * 0.9 + Y * 1.15, reach * 0.95, 0.075, 1.2, Y, 9, -0.04)
        path = catmull(path, 2)
        m.pipe(path, np.linspace(0.017, 0.005, len(path)), "6b4a63" if i % 2 else "56603f", 6)
        n = 8 if i % 3 else 5
        for k in range(n):
            t = 0.16 + 0.8 * k / (n - 1 if n > 1 else 1) * (1 if i % 3 else 0.55)
            q = t * (len(path) - 1)
            at = path[int(q)]
            along = unit(path[min(int(q) + 1, len(path) - 1)] - path[max(int(q) - 1, 0)])
            for s in BOTH:
                side = unit(np.cross(along, Y) + 1e-6) * s
                d = side * 0.9 + along * 0.45 + Y * rng.uniform(-0.05, 0.4)
                family = VIOLET if (i + k + s) % 4 == 0 else MOSS
                c = blend(family[1], family[2], rng.uniform(0.1, 0.95))
                bramble_leaf(m, at, d, unit(Y + out * 0.35 + side * 0.2), rng.uniform(0.105, 0.155), c)
        if i % 3:
            for k in range(2):
                berry(m, path[-3 - 2 * k] - Y * 0.035 + radial(a + k * 2) * 0.03, 0.026, ("7b3f9c", "5b2c7c", "94509f")[(i + k) % 3])
    for i in range(7):
        mossy(m, radial(i * 2.4) * (0.08 + 0.045 * i), 0.085, i)
    return m


def wisps():
    """Five drifting lights over marsh or grass. They return to the start of an eight second loop."""
    m = Lit("Drift", ao=0, both=True, soft=75)
    rng = Random(5)
    for i in range(11):
        a = i * 2.4
        foot = radial(a) * (0.03 + 0.012 * i)
        bend = foot + radial(a + 0.5) * 0.07 + Y * rng.uniform(0.14, 0.24)
        tip = bend + radial(a + 0.5) * 0.12 + Y * rng.uniform(0.02, 0.12)
        side = radial(a + pi / 2) * 0.019
        c = (MOSS if i % 3 else VIOLET)[1 + i % 2]
        m.face([foot - side, foot + side, bend + side, bend - side], [tint(c, 0.7)] * 2 + [c] * 2, Y + radial(a))
        m.face([bend - side, bend + side, tip], [c, c, tint(c, 1.3)], Y + radial(a))
    for i in range(5):
        a = i * 2.4
        at = V(cos(a) * (0.3 + 0.2 * i), 0.55 + 0.27 * i, sin(a) * (0.3 + 0.2 * i))
        r = 0.05 + 0.014 * (i % 3)
        orb = Mesh()
        orb.lathe(at, [(0, -r * 1.05, "8bd63f"), (r * 0.5, -r * 0.88, "9ee651"), (r * 0.86, -r * 0.48, "b8f56a"), (r, r * 0.08, "dcffa0"), (r * 0.86, r * 0.56, "eeffc4"), (r * 0.56, r * 1.0, "f4ffd2"), (r * 0.3, r * 1.45, "e2fcab"), (r * 0.12, r * 1.95, "c9f77d"), (0, r * 2.6, "9ee651")], 14, "ffffff")
        p = rng.random() * tau
        drift = [
            (8 * k / 24, 0.2 * sin(tau * k / 24 + p) - 0.2 * sin(p), 0.13 * sin(2 * tau * k / 24 + p) - 0.13 * sin(p), 0.18 * cos(tau * k / 24 + p) - 0.18 * cos(p))
            for k in range(25)
        ]
        m.part(f"Wisp {i + 1}", orb, "brew", at, {"translation": drift})
    return m


MODELS = {
    "witch-hollow-tree": {"violet": hollow_tree, "moss": partial(hollow_tree, "moss"), "bare": partial(hollow_tree, "bare")},
    "witch-crooked-tree": {"mossy": crooked, "bare": partial(crooked, "bare")},
    "witch-gloam-tree": {
        "violet": partial(gloaming, VIOLET_LEAF),
        "moss": partial(gloaming, MOSS_LEAF),
        "distant-violet": partial(gloaming, VIOLET_LEAF, True),
        "distant-moss": partial(gloaming, MOSS_LEAF, True),
    },
    "witch-toadstools": {"violet": toadstools, "green": partial(toadstools, "green")},
    "witch-runestone": {"moon": runestone, "runes": partial(runestone, "runes")},
    "witch-brambles": {None: brambles},
    "witch-wisps": {None: wisps},
}

"""River otter. Original geometry, pigments and animation for Overnight. CC0-1.0.

Run with Python 3.9+. Dimensions in the carving functions are millimetres.
Author in the first pose, with absolute coordinates, then localise at export.
"""
import argparse
import json
import random
import struct
from collections import defaultdict
from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path

O = (0, 0, 0)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x*s for x in a)


def unit(a):
    return mul(a, dot(a, a)**-.5)


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return y*k-z*j, z*i-x*k, x*j-y*i


def mix(a, b, t):
    return add(mul(a, 1-t), mul(b, t))


def rgb(col):
    if isinstance(col, str):
        return tuple(bytes.fromhex(col))
    return col


def dye(a, b, t):
    return mix(rgb(a), rgb(b), max(0, min(t, 1)))


def srgb_to_linear(col):
    def decode(x):
        return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
    return tuple(decode(min(255, max(v, 0))/255) for v in rgb(col))


def quat(x, y, z):
    # Extrinsic XYZ rotations.
    a, b, c = (radians(k)*.5 for k in (x, y, z))
    sx, sy, sz = sin(a), sin(b), sin(c)
    cx, cy, cz = cos(a), cos(b), cos(c)
    return (sx*cy*cz - cx*sy*sz, cx*sy*cz + sx*cy*sz,
            cx*cy*sz - sx*sy*cz, cx*cy*cz + sx*sy*sz)


class Mesh:
    """Indexed triangles grouped into patches with shared shading at each vertex."""
    def __init__(self, smooth=.72, variation=0):
        self.faces = []
        self.smooth = smooth
        self.variation = variation
        self.seed = random.Random(810)

    def tri(self, a, b, c, color):
        if len({a, b, c}) == 3:
            if not isinstance(color, list):
                color = [color]*3
            gain = 1 + self.seed.uniform(-self.variation, self.variation)
            self.faces.append(((a, b, c), [mul(rgb(v), gain) for v in color]))

    def quad(self, a, b, c, d, color):
        if not isinstance(color, list):
            color = [color]*4
        p, q, r, s = color
        self.tri(a, b, c, [p, q, r])
        self.tri(c, d, a, [r, s, p])

    def loft(self, rows, paint, reverse=False):
        for j, (row, nxt) in enumerate(zip(rows, rows[1:])):
            for i in range(len(row)):
                k = (i+1) % len(row)
                points = [row[i], row[k], nxt[k], nxt[i]]
                colors = paint(j, i, points) if callable(paint) else paint
                if reverse:
                    points.reverse()
                    if isinstance(colors, list):
                        colors.reverse()
                self.quad(*points, colors)

    def bake(self, pivot, deform=None):
        sums = defaultdict(lambda: O)
        normals, positions = [], {}
        for face, _ in self.faces:
            for v in face:
                if v not in positions:
                    positions[v] = deform(v) if deform else v
            a, b, c = [positions[v] for v in face]
            n = unit(cross(sub(b, a), sub(c, a)))
            normals.append(n)
            for v in face:
                sums[v] = add(sums[v], n)
        smooth = {p: unit(n) for p, n in sums.items()}
        result = []
        for (points, cols), n in zip(self.faces, normals):
            for p, color in zip(points, cols):
                normal = unit(mix(n, smooth[p], self.smooth))
                result.append((mul(sub(positions[p], pivot), .001), normal,
                               srgb_to_linear(color)))
        return result


def basis(axis, up=Y):
    axis = unit(axis)
    right = unit(cross(axis, up))
    return axis, cross(right, axis), right


def circle(center, u, v, n):
    if u == O and v == O:
        return [center]*n
    return [add(center, add(mul(u, cos(tau*i/n)), mul(v, sin(tau*i/n)))) for i in range(n)]


def egg(mesh, center, radii, color, n=10, rings=6, axis=X, up=Y):
    d, u, v = basis(axis, up)
    a, b, c = radii
    rows = []
    for j in range(rings+1):
        t = pi*(j/rings-.5)
        r = cos(t) if 0 < j < rings else 0
        rows.append(circle(add(center, mul(d, a*sin(t))), mul(u, b*r), mul(v, c*r), n))
    mesh.loft(rows, color)


def pipe(mesh, path, radii, color, n=6, up=Y):
    rows = []
    for j, (p, r) in enumerate(zip(path, radii)):
        _, u, v = basis(sub(path[min(j+1, len(path)-1)], path[max(0, j-1)]), up)
        ry, rz = r if isinstance(r, tuple) else (r, r)
        rows.append(circle(p, mul(u, ry), mul(v, rz), n))
    mesh.loft(rows, color)


class Otter:
    def __init__(self):
        self.binary = bytearray()
        self.pivots = []
        self.doc = dict(asset=dict(version="2.0", generator="Overnight river otter",
                                   copyright="Overnight • CC0-1.0"),
                        scene=0, scenes=[dict(nodes=[0])], accessors=[], bufferViews=[],
                        nodes=[], meshes=[], materials=[])
        self.clip = dict(name="Swim_loop", channels=[], samplers=[])
        self.count = 0
        palette = [("Chestnut", .64, 0), ("Brass", .36, .32)]
        for name, rough, metal in palette:
            self.doc["materials"].append(dict(name=name, pbrMetallicRoughness=dict(
                roughnessFactor=rough, metallicFactor=metal)))

    def accessor(self, rows, width, index=False):
        end = len(self.binary)
        fmt = struct.Struct("<" + ("H" if index else "f")*width)
        for row in rows:
            self.binary.extend(fmt.pack(*row))
        views = self.doc["bufferViews"]
        views.append(dict(buffer=0, byteOffset=end, byteLength=len(self.binary)-end))
        self.binary.extend(bytes(-len(self.binary) % 4))
        items = self.doc["accessors"]
        items.append(dict(bufferView=len(views)-1, count=len(rows),
                          componentType=5123 if index else 5126,
                          type=["", "SCALAR", "VEC2", "VEC3", "VEC4"][width],
                          min=list(map(min, zip(*rows))), max=list(map(max, zip(*rows)))))
        return len(items)-1

    def node(self, name, parent=None, pivot=O):
        nodes = self.doc["nodes"]
        i = len(nodes)
        shift = sub(pivot, self.pivots[parent]) if parent is not None else pivot
        nodes.append(dict(name=name, translation=mul(shift, .001)))
        if parent is not None:
            nodes[parent].setdefault("children", []).append(i)
        self.pivots.append(pivot)
        return i

    def put(self, node, mesh, material=0, forms=(), base=None):
        pivot = self.pivots[node]
        rows = mesh.bake(pivot, base)
        self.count += len(rows)//3
        # Use the same index order for every bend of the tail.
        changes = [mesh.bake(pivot, f) for f in forms]
        index, indices, keep = {}, [], []
        for i, vertex in enumerate(rows):
            key = (vertex, *(s[i][:2] for s in changes))
            if key not in index:
                index[key] = len(keep)
                keep.append(i)
            indices.append((index[key],))
        attrs = {attr: self.accessor([rows[i][j] for i in keep], 3)
                 for j, attr in enumerate(("POSITION", "NORMAL", "COLOR_0"))}
        if forms:
            # Supply an orthogonal tangent on morph meshes. UV-free surfaces
            # cannot use tangent generation during engine import.
            tangents = []
            for i in keep:
                normal = rows[i][1]
                up = Y if abs(normal[1]) < .98 else X
                tangents.append((*unit(cross(normal, up)), 1))
            attrs["TANGENT"] = self.accessor(tangents, 4)
        prim = dict(attributes=attrs, indices=self.accessor(indices, 1, True), material=material)
        meshes = self.doc["meshes"]
        child = self.doc["nodes"][node]
        if "mesh" not in child:
            child["mesh"] = len(meshes)
            meshes.append(dict(name=child["name"], primitives=[]))
        data = meshes[child["mesh"]]
        data["primitives"].append(prim)
        if changes:
            prim["targets"] = []
            for shape in changes:
                prim["targets"].append({attr: self.accessor(
                    [sub(shape[i][j], rows[i][j]) for i in keep], 3)
                    for j, attr in enumerate(("POSITION", "NORMAL"))})
            data.update(weights=[0]*len(forms),
                        extras=dict(targetNames=["Bend%d" % i for i in range(1, len(forms)+1)]))

    def track(self, node, prop, fn, steps=80):
        times = [(3.2*i/steps,) for i in range(steps+1)]
        values = [fn((i % steps)/steps) for i in range(steps+1)]
        if prop == "weights":
            values = [(v,) for row in values for v in row]
        if prop == "rotation":
            values = [quat(*row) for row in values]
        if prop == "translation":
            start = self.doc["nodes"][node]["translation"]
            values = [add(start, mul(row, .001)) for row in values]
        sampler = dict(input=self.accessor(times, 1), output=self.accessor(values, len(values[0])))
        self.clip["channels"].append(dict(sampler=len(self.clip["samplers"]),
                                         target=dict(node=node, path=prop)))
        self.clip["samplers"].append(sampler)

    def write(self, path):
        self.doc.update(buffers=[dict(byteLength=len(self.binary))], animations=[self.clip])
        js = json.dumps(self.doc, separators=(",", ":"), allow_nan=False).encode()
        js += b" "*(-len(js) % 4)
        size = 28 + len(js) + len(self.binary)
        assert size < 2_000_000 and self.count < 8000
        print(path.name, self.count, "triangles,", size, "bytes")
        path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, size, len(js), b"JSON") +
                         js + struct.pack("<I4s", len(self.binary), b"BIN") + self.binary)


def pelt(mesh, profile, paint, n=24):
    """Each cross section gives x, height, depth radius, width radius and bib angle."""
    rows = []
    for x, y, h, w, edge in profile:
        row = []
        for i in range(n):
            side = min(i, n-i)/(n/2)
            angle = radians(2*edge*side if side <= .5 else edge+(2*side-1)*(180-edge))
            row.append((x, y+h*cos(angle), w*sin(angle)*(1 if i < n/2 else -1)))
        rows.append(row)
    mesh.loft(rows, lambda j, i, pts: paint(j, min(i, n-i-1), pts))
    return rows


def flecks(mesh, rows, clusters):
    """Tapered guard hairs. Follow the diagonals of the underlying triangles."""
    for j, i, brush in clusters:
        for sign in (1, -1):
            a, b, c, d = (rows[j][sign*i], rows[j][sign*(i+1)], rows[j+1][sign*(i+1)],
                          rows[j+1][sign*i])
            normal = unit(mul(cross(sub(b, a), sub(d, a)), sign))

            def point(x, y):
                # On the far side the quadrilateral is triangulated the other way.
                if sign < 0:
                    p, q, r, t = b, a, d, c
                    y = 1-y
                else:
                    p, q, r, t = a, b, c, d
                v = add(add(mul(p, 1-max(x, y)), mul(r, min(x, y))),
                        add(mul(t, max(x-y, 0)), mul(q, max(y-x, 0))))
                return add(v, mul(normal, 1.5))

            for x, y, dx, dy, thickness, pigment in brush:
                tail = point(x-dx, y+dy)
                left = point(x-.3*dx, y+.3*dy-thickness)
                head = point(x, y)
                right = point(x-.3*dx, y+.3*dy+thickness)
                if sign < 0:
                    left, right = right, left
                mesh.quad(tail, right, head, left, pigment)


def face(model, parent):
    skull = model.node("Head", parent, (186, 81, 0))
    fur = Mesh(.73, .035)
    sections = [
        (125, 88, 0, 0, 114), (138, 96, 55, 69, 114), (159, 104, 83, 99, 112),
        (192, 110, 100, 124, 110), (232, 110, 110, 140, 106),
        (263, 107, 112, 144, 94), (292, 106, 106, 140, 91),
        (320, 105, 96, 124, 96), (340, 104, 83, 108, 93), (356, 103, 69, 89, 81),
        (368, 100, 53, 69, 72), (377, 99, 34, 49, 56), (381, 100, 0, 0, 45)]

    def paint(j, i, pts):
        if i >= 6:
            return [dye("be8156", "ffe8b6", (x-167)/177+(y-50)/240) for x, y, z in pts]
        hue = ["a4532e", "ae5f30", "bd6d34", "b96736", "ad5c32", "a6522c"][i]
        if j >= 7 and i in (3, 4, 5):
            hue = "8f4229"
        return [dye("5d302c", hue, .23 + .8*(x-122)/218) for x, y, z in pts]
    rows = pelt(fur, sections, paint)
    cheek = [(.86, .15, .78, .41, .076, "dd8952"),
             (.77, .50, .49, .34, .062, "e49c57"),
             (.55, .23, .45, .23, .047, "bf6943")]
    crown = [(.93, .13, .82, .27, .09, "ce7a3b"),
             (.66, .45, .62, .26, .06, "e19047"),
             (.90, .74, .40, .15, .04, "d48442")]
    shadow = [(.89, .17, .58, .18, .1, "773829"), (.72, .54, .59, .19, .06, "844128")]
    flecks(fur, rows, [(6, 4, cheek), (5, 5, shadow), (6, 5, shadow),
                       (4, 2, shadow), (6, 0, crown), (5, 1, crown[:2])])
    # Lower jaw and the two pads either side of the nose.
    egg(fur, (347, 69, 0), (47, 32, 70), "ffe9c1", 16, 8)
    for s in [-1, 1]:
        egg(fur, (366, 104, 38*s), (46, 39, 54),
            lambda j, i, pts: [dye("edb774", "fff0c6", (x-335)/58) for x, y, z in pts],
            14, 8, (1, 0, -.28*s))
        # A short folded ear with the inside set below the rim.
        axis, u, v = basis((.78, .23, s*.68))
        center = (207, 165, 113*s)
        shells = [(-28, 0), (-20, 24), (-7, 32), (5, 33), (12, 27),
                  (13, 21), (5, 17), (1, 9), (2, 0)]
        rims = [circle(add(center, mul(axis, d)), mul(u, r), mul(v, r), 14) for d, r in shells]
        colors = ["653231", "723430", "87432c", "b36239", "e29962",
                  "90452f", "52222a", "6c2f2e", "9e4942"]
        fur.loft(rims, lambda j, i, pts: [colors[j]]*2 + [colors[j+1]]*2)
        # Brows taper out toward the temples.
        pipe(fur, [(355, 176, s*37), (348, 182, s*47), (338, 184, s*59),
                   (327, 183, s*68), (318, 178, s*79)],
             [0, 4.6, 5.1, 3.4, 0], "f3b76a", 6)
    model.put(skull, fur)

    wet = Mesh(.84)
    for s, name in [(-1, "Left"), (1, "Right")]:
        p = (349, 153, s*69)
        eye = model.node(name+"Eye", skull, p)
        axis, u, v = basis((.78, .39, s*.49))
        iris = Mesh(.91)
        # Amber lower lid, dark limbal ring, ink pupil, reflected sky.
        rings = [(-14, 0), (-6, 24), (-1, 26), (2, 23), (8, 21), (13, 17),
                 (16, 12), (18, 6), (18.5, 0)]
        lids = [circle(add(p, mul(axis, d)), mul(u, r*1.04), mul(v, r), 16) for d, r in rings]

        def pigment(j, i, pts):
            if j == 2:
                return [dye("fdc36c", "5c2f22", (a[1]-132)/35) for a in pts]
            if j in (3, 4):
                return [dye("944423", "130e18", (a[1]-132)/14) for a in pts]
            return "49252a" if j < 2 else "110e18"
        iris.loft(lids, pigment)
        egg(iris, add(add(p, mul(axis, 15)), add(mul(v, -6), mul(u, 9))),
            (4.2, 6, 5.5), "ffffed", 9, 4, axis)
        egg(iris, add(add(p, mul(axis, 16)), add(mul(v, 7), mul(u, -6))),
            (2, 2.3, 2.3), "ffdda2", 7, 4, axis)
        model.put(eye, iris, 0)
        model.track(eye, "scale", lambda t: (1, 1-.96*max(0, 1-abs(t-.65)*40), 1))
        # Curved smile, dotted whisker roots, swept whiskers.
        pipe(wet, [(406, 96, 0), (405, 88, s*4), (399, 77, s*22),
                   (395, 73, s*36), (393, 75, s*51), (389, 82, s*64)],
             [0, 2.6, 2.9, 2.9, 2.5, 0], "49232a", 6, X)
        outward, _, lateral = basis((1, 0, -.28*s))
        for y, z in [(13, 15), (1, 25), (10, 35), (-8, 14)]:
            x = 46*sqrt(1-(y/39)**2-(z/54)**2)-1.3
            center = add((366, 104+y, 38*s), add(mul(outward, x), mul(lateral, z*s)))
            egg(wet, center, (2.4, 2.35, 2.6), "ae683b", 7, 4)
        for j, (height, tip, reach) in enumerate([(115, 127, 166), (106, 91, 180), (98, 56, 157)]):
            pipe(wet, [(397, height, s*56), (397, height+3, s*76),
                       (390, (height+tip)/2+10, s*(reach*.68)),
                       (372, tip+9, s*(reach*.88)), (348-6*j, tip, s*reach)],
                 [1.2, 2.2, 1.9, 1.25, 0], "fff0be", 5)

    # Broad heart-shaped nose, narrow at its lower point.
    nose = []
    for x, y, h, w in [(374, 132, 0, 0), (385, 134, 18, 32), (399, 134, 21, 37),
                       (412, 132, 18, 34), (419, 132, 12, 26), (423, 131, 0, 0)]:
        row = []
        for i in range(16):
            a = tau*i/16
            row.append((x, y+h*cos(a), w*sin(a)*(1+.37*cos(a))))
        nose.append(row)
    wet.loft(nose, lambda j, i, ps: [dye("180f19", "422b2d", (y-122)/32) for x, y, z in ps])
    for s in (-1, 1):
        egg(wet, (416, 133, s*22), (4, 5.5, 9), "100c14", 8, 4, (1, 0, s*.48))
    egg(wet, (407, 151, -8), (2, 3, 11), "ffd99f", 8, 4, (.46, 1, -.18), X)
    pipe(wet, [(418, 128, 0), (414, 112, 0), (409, 100, 0), (405, 90, 0), (403, 86, 0)],
         [0, 2.9, 2.7, 2.5, 0], "321522", 6, Z)
    model.put(skull, wet)
    return skull


def swim(model, node, mesh, deform, rate=4, samples=8):
    # Sample absolute poses, including the base at phase zero. Linear segments
    # include the wrap interval from the last shape back to the base.
    poses = [deform(tau*i/samples) for i in range(samples)]
    model.put(node, mesh, forms=poses[1:], base=poses[0])

    def weights(t):
        a = t*rate*samples
        p = int(a)
        values = [0]*samples
        values[p % samples] = 1-(a-p)
        values[(p+1) % samples] = a-p
        return values[1:]
    model.track(node, "weights", weights, rate*samples)


def body():
    mesh = Mesh(.72, .043)
    # Swept back, broad hips and a long tapered paddle.
    outline = [
        (-719, 0, 0, 0, 148), (-710, 0, 10, 10, 150), (-690, 0, 15, 16, 150),
        (-660, 0, 18, 21, 150), (-625, 0, 20, 24, 150), (-588, 0, 22, 27, 150),
        (-550, 0, 25, 31, 150), (-511, 0, 29, 35, 150), (-472, 0, 33, 41, 150),
        (-430, 0, 38, 47, 150), (-386, 0, 45, 54, 150), (-342, 0, 55, 68, 150),
        (-299, -2, 68, 87, 150), (-255, -3, 88, 112, 150), (-198, -4, 103, 126, 148),
        (-140, -3, 105, 128, 145), (-75, -5, 98, 118, 133), (-16, -7, 92, 113, 118),
        (44, -2, 94, 116, 111), (90, 15, 96, 115, 107), (126, 42, 93, 108, 103),
        (158, 63, 89, 103, 101), (195, 79, 89, 103, 99), (235, 90, 72, 88, 98),
        (252, 99, 0, 0, 99)]

    def shade(j, i, pts):
        if i >= 5 and j >= 16:
            return [dye("a55b36", "f7d196", (x+75)/167) for x, y, z in pts]
        color = ["904827", "a7552c", "9d4d28", "8c432b", "783929", "6e3026",
                 "713428", "723526", "79372b", "81402d"][i]
        return [dye("44222b", dye("693329", color, (x+630)/430),
                    .88 + y*.002 - .16*(j > 18)) for x, y, z in pts]
    rows = pelt(mesh, outline, shade, 20)
    ripple = [(.9, .14, .76, .25, .060, "b96839"), (.84, .28, .42, .15, .038, "de8b47"),
              (.53, .51, .49, .2, .056, "c6763f"), (.70, .68, .48, .19, .03, "a65a32")]
    guard = [(.90, .11, .65, .4, .046, "7e3525"), (.94, .39, .38, .23, .05, "8e4028"),
             (.48, .53, .39, .27, .04, "c06937")]
    flecks(mesh, rows, [(14, 1, ripple), (15, 1, ripple[:2]), (14, 2, guard),
                         (16, 2, guard), (17, 2, ripple[1:]), (18, 1, ripple),
                         (17, 0, guard[:2]), (15, 0, guard[1:])])

    def sweep(phase):
        # Integrate the tangent along the tail to keep its length. The pitch
        # wave trails the hips. Yaw opens into a slower S at the tip.
        center = (-255, -3, 0)
        frames = {}
        prev = center[0]
        for x, y, h, w, edge in reversed(outline[:13]):
            f = (-x-255)/464
            yaw = .76*(f**.72)*cos(phase+1.6-3.6*f)
            pitch = .245*f*sin(phase+1.4-4.8*f) - .055*(1-f)
            d, u, v = basis((cos(pitch)*cos(yaw), sin(pitch), -cos(pitch)*sin(yaw)))
            center = add(center, mul(d, x-prev))
            frames[x] = (center, u, v, y)
            prev = x

        def positioned(p):
            x, y, z = p
            if x not in frames:
                return p
            c, u, v, cy = frames[x]
            return add(c, add(mul(u, y-cy), mul(v, z)))
        return positioned
    return mesh, sweep


def legs(model, root):
    for s, name in [(-1, "Left"), (1, "Right")]:
        for hind in (False, True):
            shoulder = (-192 if hind else 82, -16, 77*s)
            joint = model.node(name+("Hip" if hind else "Shoulder"), root, shoulder)
            limb = Mesh(.7, .018)
            def point(x, y, z):
                return add(shoulder, (x, y, s*z))
            if hind:
                path = [point(*v) for v in [(43, 8, -10), (19, 3, 4), (-24, -5, 13),
                                             (-66, -16, 17), (-114, -18, 21), (-126, -19, 23)]]
                sizes = [0, 49, (61, 54), 43, (25, 27), 0]
                wrist = point(-106, -19, 21)
            else:
                path = [point(*v) for v in [(22, 36, -15), (12, 19, 8), (-5, -8, 24),
                                             (-18, -28, 41), (-25, -41, 67), (-29, -47, 75)]]
                sizes = [0, 32, 40, 32, 22, 0]
                wrist = point(-23, -41, 64)
            pipe(limb, path, sizes, lambda j, i, pts: dye("8c452a", "492328", j/5), 10)
            model.put(joint, limb)
            paw = model.node(name+("HindPaw" if hind else "ForePaw"), joint, wrist)
            digits = Mesh(.68)
            direction = unit((-1, -.14, s*(.30 if hind else .85)))
            d, u, v = basis(direction)
            length = 54 if hind else 43
            egg(digits, add(wrist, mul(d, length*.57)), (length, 17, length*.66),
                "512a25", 12, 6, d)
            for j in range(-2, 3):
                a = j/2
                p = add(add(wrist, mul(d, length*(1.46-.34*a*a))), mul(v, length*a*.55))
                egg(digits, p, (length*.39, 9, length*.167),
                    "603026" if j % 2 else "57272a", 7, 4, add(d, mul(v, a*.34)))
            model.put(paw, digits)
            def stroke(t):
                return 4*tau*t + (0 if s > 0 else pi) + (1.91 if hind else 0)
            model.track(joint, "rotation", lambda t: (
                s*10*sin(stroke(t)), s*(13 if hind else 38)*cos(stroke(t)),
                (13 if hind else 7)+12*sin(stroke(t))))
            model.track(paw, "rotation", lambda t: (
                s*14*sin(stroke(t)-.8), s*(11 if hind else 15)*cos(stroke(t)-.7), 12*sin(stroke(t)-.48)))


def scarf(model, parent):
    """Bias-cut neckerchief. Its top knot is deliberately off-centre."""
    collar = model.node("Neckerchief", parent, (128, 48, 0))
    cloth = Mesh(.57, .021)
    # The low point hangs below the chin. Pleats gather at the clasp.
    folds = [(-36, -49), (-55, 5), (-49, 11), (-41, 14), (-26, 12),
             (-21, 9), (-13, 14), (8, 19), (19, 17), (29, 12), (34, 6), (26, -43)]
    rows = []
    for dx, r in folds:
        row = []
        for i in range(24):
            a = tau*i/24
            t = dx/50
            top = cos(a)
            point = max(0, -top)**13
            x = 133 + dx - 26*top + 8*sin(a) + 20*point
            y = 35 + dx*.58 + (97+r)*top + 4*cos(3*a) - (1-t)*8*point + 10*point
            z = (111+r-8*t)*sin(a)
            row.append((x, y, z))
        rows.append(row)
    colors = ["981d25", "c02a24", "f44627", "ffe297", "c12620", "ef3724",
              "ff4e29", "f83722", "d42621", "ff5b2b", "ad1b24"]
    cloth.loft(rows, lambda j, i, pts: colors[j])
    knot = (94, 137, 70)
    egg(cloth, knot, (40, 34, 45), "d6241b", 12, 6, (1, 0, .4))
    egg(cloth, (78, 138, 77), (22, 36, 45), "ff4223", 12, 6, (1, -.2, -.22))
    model.put(collar, cloth)
    # Brass clasp with a dark recessed well and a sunlit centre.
    metal = Mesh(.51)
    d, u, v = basis((-.09, 1, .76), X)
    centers = [(7, 0), (16, 25), (28, 30), (34, 30), (38, 27),
               (39, 23), (35, 20), (36, 17), (43, 11), (46, 0)]
    disc = [circle(add(add(knot, (-6, 0, 0)), mul(d, h+9)), mul(u, r), mul(v, r), 20) for h, r in centers]
    brass = ["80391b", "a55019", "ba6517", "ffb833", "fff29c", "cc6b14",
             "864316", "ffc246", "ffdb5d"]
    metal.loft(disc, lambda j, i, pts: brass[j])
    model.put(collar, metal, 1)

    # Two folds release in different directions, each with its own flutter.
    for short in (False, True):
        ribbon = Mesh(.6, .018)
        end = model.node("ShortEnd" if short else "LongEnd", collar, knot)
        lengths = [0, .13, .25, .37, .49, .6, .64, .755, .82, .9, 1]
        rows = []
        sections = {}
        for t in lengths:
            height = 145 + 13*sin(t*4) - (2 if short else 18)*t
            center = (90 - t*(171 if short else 250), height,
                      66 + t*(-94 if short else 99))
            # Look down -X. A small ridge runs the full length of the fabric.
            width = (17 + 24*sin(pi*t*.9))*(.94 if short else 1.05)
            row = []
            for h, w in [(4, -1), (9, 0), (3, 1), (-3, 1), (1, 0), (-3, -1)]:
                x = center[0] + w*width*(-.42 if short else .36) + (1-w*w)*27*t**8
                p = (x, center[1] + h + w*(6+(4 if short else 11)*t), center[2] - width*w)
                row.append(p)
                sections[p] = t, w
            rows.append(row)
        ribbon.loft(rows, lambda j, i, ps: ("ffe49a" if j == 6 else
                    ("ff4523" if i < 2 else ("bb241b" if i in (2, 5) else "e12a21"))))
        for i in (0, -1):
            for j in range(1, 5):
                tri = (rows[i][0], rows[i][j], rows[i][j+1])
                ribbon.tri(*(tri if i == -1 else reversed(tri)), "db2c22")

        def flutter(a):
            def wave(p):
                t, w = sections[p]
                phase = a - 6*t + (.7 if short else -.3)
                return add(p, (4*t*sin(phase+1), (23*sin(phase)+10*w*cos(phase))*t,
                               t*14*cos(phase)))
            return wave
        swim(model, end, ribbon, flutter, rate=8, samples=6)


def build(path, rescue):
    model = Otter()
    origin = model.node("RiverOtter")
    root = model.node("Float", origin)
    head = face(model, root)
    legs(model, root)
    fur, sweep = body()
    swim(model, model.node("BackAndTail", root, (-255, -3, 0)), fur, sweep)
    if rescue:
        scarf(model, root)
    else:
        model.doc["materials"].pop()  # The wild swimmer has no brass hardware.
    model.track(root, "translation", lambda t: (3*sin(8*tau*t), 6*sin(4*tau*t), 0))
    model.track(root, "rotation", lambda t: (
        4*sin(4*tau*t), 3*sin(4*tau*t+.8), 1.7*sin(4*tau*t-.3)))
    model.track(head, "rotation", lambda t: (3*sin(t*tau)-2*sin(4*tau*t),
                                           6*sin(t*tau)-3*sin(4*tau*t+.5),
                                           2*sin(2*tau*t)-1.15*sin(4*tau*t)))
    model.write(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    target = parser.parse_args().destination
    (target/"states").mkdir(parents=True, exist_ok=True)
    build(target/"model.glb", False)
    build(target/"states"/"rescue.glb", True)

# SPDX-License-Identifier: CC0-1.0
"""Small indexed mesh workshop. Author in millimetres and sRGB, store metres and linear RGB."""
import json
import struct
from functools import lru_cache
from math import cos, radians, sin, sqrt, tau

O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
PAINT, METAL, WOOD, LIGHT = range(4)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x*k for x in a)


def unit(a):
    return mul(a, 1 / sqrt(sum(x*x for x in a)))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def frame(axis):
    w = unit(axis)
    u = unit(cross(Z if abs(w[2]) < .95 else X, w))
    return u, cross(w, u), w


def point(p, u, v, x, y):
    return add(p, add(mul(u, x), mul(v, y)))


def centre(ps):
    return tuple(sum(xs)/len(ps) for xs in zip(*ps))


@lru_cache(None)
def linear(hexcode):
    def convert(i):
        c = int(hexcode[i:i+2], 16)/255
        return c / 12.92 if c <= .04045 else ((c + .055)/1.055)**2.4
    return tuple(convert(i) for i in (0, 2, 4))


def tint(c, k):
    return tuple(min(1, v*k) for v in (linear(c) if isinstance(c, str) else c))


class Part:
    """Rigid mesh with its own transform. Points and pivots use rest-world coordinates."""
    def __init__(self, name, pivot=O, parent=None):
        self.name, self.pivot, self.parent = name, pivot, parent
        self.surfaces = {}

    def face(self, pts, color, mat=PAINT, smooth=None):
        # Convex polygons. Keep hard edges at changes of section.
        normal = unit(cross(sub(pts[1], pts[0]), sub(pts[-1], pts[0])))
        verts, indices = self.surfaces.setdefault(mat, ({}, []))
        ids = []
        for i, p in enumerate(pts):
            c = color[i] if isinstance(color, list) else color
            n = smooth[i] if smooth else normal
            key = mul(sub(p, self.pivot), .001), n, linear(c) if isinstance(c, str) else c
            ids.append(verts.setdefault(key, len(verts)))
        for i in range(2, len(ids)):
            indices.extend((ids[0], ids[i-1], ids[i]))

    def loft(self, rings, bands, mat=PAINT, caps=None, smooth=0):
        """Join corresponding points on CCW sections. Bands can supply a paint function."""
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            faces = [(a[j-1], a[j], b[j], b[j-1]) for j in range(len(a))]
            if smooth:
                normals = [unit(cross(sub(q, p), sub(s, p))) for p, q, r, s in faces]
            for j, pts in enumerate(faces):
                c = bands(i, j) if callable(bands) else bands[i]
                ns = None
                if smooth:
                    def blend(k):
                        return unit(add(mul(normals[j], 2-smooth), mul(normals[k], smooth)))
                    l, r = blend(j-1), blend((j+1) % len(faces))
                    ns = (l, r, r, l)
                self.face(pts, c, mat, ns)
        if caps:
            self.face(rings[0][::-1], caps[0], mat)
            self.face(rings[-1], caps[1], mat)

    def turn(self, p, axis, profile, colors, n=12, mat=METAL, smooth=.65, closed=False, phase=0):
        """Spin a list of (axial offset, radius) around a shaft."""
        u, v, w = frame(axis)
        angles = [phase + tau*j/n for j in range(n)]
        rings = [[point(add(p, mul(w, h)), u, v, r*cos(a), r*sin(a)) for a in angles]
                 for h, r in profile]
        if isinstance(colors, str):
            colors = [colors]*len(rings)
        if closed:
            self.loft(rings + [rings[0]], colors, mat, smooth=smooth)
        else:
            self.loft(rings, colors, mat, (colors[0], colors[-1]), smooth)

    def rod(self, a, b, r, color, n=8, mat=METAL):
        axis = sub(b, a)
        self.turn(a, axis, [(0, r), (sqrt(sum(x*x for x in axis)), r)], color, n, mat)

    def tablet(self, pts, depth, colors, mat=PAINT, inset=.83):
        """Double-bevel a convex plate, centered on its design plane."""
        c = centre(pts)
        if sum(x*y for x, y in zip(cross(sub(pts[1], pts[0]), sub(pts[-1], pts[0])), depth)) < 0:
            pts = pts[::-1]
        rings = [[point(c, sub(p, c), depth, s, d) for p in pts]
                 for d, s in ((-.5, inset), (-.24, 1), (.24, 1), (.5, inset))]
        self.loft(rings, colors, mat, (colors[-1], colors[-1]))


def save(path, parts, clips):
    """Write a self-contained glTF with local rotation tracks and one surface per finish."""
    data = bytearray()
    doc = dict(asset=dict(version='2.0', generator='Overnight Riverworks', copyright='CC0-1.0'),
               scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[],
               animations=[], buffers=[], bufferViews=[], accessors=[])
    finishes = [('Kiln enamel', .08, .38), ('Burnished brass', .42, .34),
                ('Waxed wood', 0, .72), ('Beacon', .12, .28)]
    materials = {}
    triangles = 0

    def accessor(rows, index=False):
        data.extend(bytes(-len(data) % 4))
        fmt = 'H' if index else 'f'
        width = len(rows[0])
        chunk = b''.join(struct.pack('<'+fmt*width, *r) for r in rows)
        doc['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=len(chunk)))
        data.extend(chunk)
        doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1,
                                     componentType=5123 if index else 5126,
                                     type='SCALAR' if width == 1 else 'VEC%d' % width,
                                     count=len(rows), min=list(map(min, zip(*rows))),
                                     max=list(map(max, zip(*rows)))))
        return len(doc['accessors'])-1

    points = []
    for i, part in enumerate(parts):
        if part.parent:
            doc['nodes'][parts.index(part.parent)].setdefault('children', []).append(i)
        else:
            doc['scenes'][0]['nodes'].append(i)
        delta = sub(part.pivot, part.parent.pivot if part.parent else O)
        doc['nodes'].append(dict(name=part.name, translation=mul(delta, .001), mesh=i))
        mesh = dict(name=part.name, primitives=[])
        doc['meshes'].append(mesh)
        for mat, (verts, indices) in part.surfaces.items():
            if mat not in materials:
                name, metal, rough = finishes[mat]
                m = dict(name=name, pbrMetallicRoughness=dict(metallicFactor=metal, roughnessFactor=rough))
                if mat == LIGHT:
                    m['emissiveFactor'] = [.88, .42, .072]
                materials[mat] = len(materials)
                doc['materials'].append(m)
            pos, normal, color = list(zip(*verts))
            points.extend(add(p, mul(part.pivot, .001)) for p in pos)
            attr = dict(POSITION=accessor(pos), NORMAL=accessor(normal), COLOR_0=accessor(color))
            mesh['primitives'].append(dict(attributes=attr, material=materials[mat],
                                           indices=accessor([(j,) for j in indices], True)))
            triangles += len(indices)//3

    for name, tracks in clips.items():
        anim = dict(name=name, channels=[], samplers=[])
        for part, axis, keys in tracks:
            times, rotations = [], []
            for time, deg in keys:
                a = radians(deg)*.5
                times.append((time,))
                rotations.append(mul(axis, sin(a)) + (cos(a),))
            target = dict(node=parts.index(part), path='rotation')
            anim['channels'].append(dict(sampler=len(anim['samplers']), target=target))
            anim['samplers'].append(dict(input=accessor(times), output=accessor(rotations),
                                         interpolation='LINEAR'))
        doc['animations'].append(anim)

    data.extend(bytes(-len(data) % 4))
    doc['buffers'].append(dict(byteLength=len(data)))
    header = json.dumps(doc, separators=(',', ':')).encode()
    header += b' ' * (-len(header) % 4)
    blob = struct.pack('<4sIII4s', b'glTF', 2, 28+len(header)+len(data), len(header), b'JSON')
    blob += header + struct.pack('<I4s', len(data), b'BIN\0') + data
    bounds = [(round(min(c), 4), round(max(c), 4)) for c in zip(*points)]
    print(path, bounds, triangles, 'tris,', len(blob), 'bytes')
    assert triangles < 8000 and len(blob) < 2_000_000
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)

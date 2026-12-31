"""Read a kit model as plain arrays, Z up, ready to plant in a rendered scene."""

from io import BytesIO
import json
import struct

import numpy as np
from PIL import Image

from build import KIT
from vistamath import encoded, linear

TYPES = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def folder(key):
    return next(p for p in (KIT / 'originals' / key, KIT / 'sourced' / key) if p.is_dir())


def matrix(node):
    m = np.eye(4)
    if 'matrix' in node:
        return np.array(node['matrix']).reshape(4, 4).T
    x, y, z, w = node.get('rotation', (0, 0, 0, 1))
    turn = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m[:3, :3] = turn * np.array(node.get('scale', (1, 1, 1)))
    m[:3, 3] = node.get('translation', (0, 0, 0))
    return m


def read(key, state=None):
    """One dict per primitive: points, faces, uv, linear colour, texture and alpha cutoff."""
    base = folder(key)
    meta = json.loads((base / 'metadata.json').read_bytes())
    path = base / 'model.glb' if state in (None, meta.get('defaultState')) else base / f'states/{state}.glb'
    raw = path.read_bytes()
    n = struct.unpack('<I', raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def view(i):
        v = doc['bufferViews'][i]
        start = v.get('byteOffset', 0)
        return data[start:start + v['byteLength']], v.get('byteStride')

    def values(i):
        a = doc['accessors'][i]
        buffer, stride = view(a['bufferView'])
        kind, width, start = np.dtype('<' + TYPES[a['componentType']]), WIDTH[a['type']], a.get('byteOffset', 0)
        if stride and stride != kind.itemsize * width:
            out = np.stack([np.frombuffer(buffer, kind, width, start + stride * k) for k in range(a['count'])])
        else:
            out = np.frombuffer(buffer, kind, a['count'] * width, start).reshape(-1, width)
        return out.astype('f') / np.iinfo(kind).max if a.get('normalized') else out

    images, parts = {}, []

    def image(i):
        if i not in images:
            source = doc['images'][doc['textures'][i]['source']]
            images[i] = Image.open(BytesIO(view(source['bufferView'])[0])).convert('RGBA')
        return images[i]

    def visit(i, parent):
        node = doc['nodes'][i]
        m = parent @ matrix(node)
        for prim in doc['meshes'][node['mesh']]['primitives'] if 'mesh' in node else []:
            at = prim['attributes']
            v = values(at['POSITION']).astype('f8') @ m[:3, :3].T + m[:3, 3]
            f = values(prim['indices']).astype('i4').reshape(-1, 3) if 'indices' in prim else np.arange(len(v)).reshape(-1, 3)
            mat = doc['materials'][prim['material']] if 'material' in prim else {}
            pbr = mat.get('pbrMetallicRoughness', {})
            tint = np.array(pbr.get('baseColorFactor', (1, 1, 1, 1)), dtype='f')[:3]
            colour = values(at['COLOR_0'])[:, :3].astype('f') if 'COLOR_0' in at else np.ones((len(v), 3), dtype='f')
            parts.append(dict(
                v=np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).astype('f'), f=f, colour=colour * tint,
                uv=values(at['TEXCOORD_0']).astype('f') if 'TEXCOORD_0' in at else np.zeros((len(v), 2), dtype='f'),
                texture=image(pbr['baseColorTexture']['index']) if 'baseColorTexture' in pbr else None,
                cut=mat.get('alphaCutoff', 0.5) if mat.get('alphaMode') == 'MASK' else None))
        for child in node.get('children', []):
            visit(child, m)

    for root in doc['scenes'][doc.get('scene', 0)]['nodes']:
        visit(root, np.eye(4))
    return parts


def height(parts):
    z = np.concatenate([p['v'][:, 2] for p in parts])
    return float(z.max() - min(0, z.min()))


def panes(part):
    """Faces painted as lit glass: full red, warm green and little blue. Skip brass, ochre walls and thin trim."""
    c = part['colour'][part['f']].mean(1)
    if part['texture'] is not None:
        t = linear(np.asarray(part['texture'].convert('RGB')) / 255)
        u, v = (part['uv'][part['f']].mean(1) % 1).T
        c = c * t[np.minimum((v * len(t)).astype(int), len(t) - 1), np.minimum((u * t.shape[1]).astype(int), t.shape[1] - 1)]
    r, g, b = encoded(c).T
    p = part['v'][part['f']]
    long = np.max([np.linalg.norm(p[:, i] - p[:, i - 1], axis=1) for i in range(3)], 0)
    thin = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / np.maximum(long, 1e-6)
    glass = (r > 0.93) & (g > 0.62) & (g < 0.93) & (b < 0.64) & (r - b > 0.33)
    return (glass & (thin > 0.045) & (long < 8 * thin + 0.5)).astype('f')

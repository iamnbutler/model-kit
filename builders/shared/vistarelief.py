"""Turn rendered depth layers into light meshes that keep their place when the camera moves.

Each layer stores its picture in bearing and elevation from the Alpine eye. The solid part is a JPEG
on a mesh that follows the ground. The broken edge along the top, such as trees against the distance,
is a second mesh with real alpha.
"""

from io import BytesIO
import json
import struct
import warnings

import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.ndimage import distance_transform_edt, gaussian_filter, median_filter

from alpinehill import EYE
from vistamath import F, native, packed, ptr


def squeeze(d, near=66., scale=38.):
    """Bring kilometres of depth inside the 288 m sky. Distances up to `near` stay true."""
    return np.where(d < near, d, near + scale * np.log1p(np.maximum(d - near, 0) / scale))


def stretch(d, near=66., scale=38.):
    return np.where(d < near, d, near + scale * np.expm1((np.maximum(d, near) - near) / scale))


def bleed(rgb, shown):
    """Carry edge colours outward so mipmaps never pick up black."""
    if shown.all():
        return rgb
    return rgb[tuple(distance_transform_edt(~shown, return_distances=False, return_indices=True))]


def quantise(rgba, seed=0):
    """A 256-entry palette with alpha, from k-means in premultiplied colour and error diffusion."""
    def space(p):
        p = p.astype('f')
        return np.concatenate([p[..., :3] * (0.35 + 0.65 * p[..., 3:] / 255), p[..., 3:] * 0.9], -1)

    shown, rng = rgba[..., 3] >= 4, np.random.default_rng(seed)
    pixels = rgba[shown]
    take = pixels[rng.integers(0, len(pixels), min(90_000, len(pixels)))]
    points, solid = space(take), take[:, 3] > 253
    soft = max(24, min(80, int(229 * (~solid).mean() + 20)))
    centres = []
    for group, count in ((solid, 255 - soft), (~solid, soft)):
        some = points[group]
        if len(some) >= count:
            swatch = Image.fromarray(take[group][:, :3].reshape(-1, 1, 3)).quantize(count, method=Image.Quantize.MEDIANCUT)
            label = np.asarray(swatch).ravel()
            start = np.stack([some[label == k].mean(0) for k in np.unique(label)])
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')  # An unused entry is harmless.
                some = kmeans2(some, start, iter=14, minit='matrix')[0]
        centres.append(some if len(some) else points[:1])
    centres[0][:, 3] = 255 * 0.9
    palette = packed(np.concatenate(centres))
    opaque = np.repeat([1, 0], [len(c) for c in centres]).astype('u1')
    out = np.zeros(shown.shape, dtype='u1')
    native('vistamath').diffuse(shown.shape[1], shown.shape[0], ptr(packed(space(rgba))), ptr(packed(shown, 'u1')), len(palette),
                                ptr(palette), ptr(opaque), F(0.92), ptr(out))
    alpha = np.clip(palette[:, 3:] / 0.9, 0, 255)
    table = np.concatenate([palette[:, :3] / (0.35 + 0.65 * alpha / 255), alpha], 1)
    table = np.concatenate([[[128, 128, 128, 0]], np.clip(np.round(table), 0, 255)]).astype('u1')
    image = Image.fromarray(out)
    image.putpalette(table[:, :3].tobytes())
    image.info['transparency'] = table[:, 3].tobytes()
    return image


def body(full, least):
    """Top and bottom row of the solid part of every column: the lowest run that reaches the bottom of the picture or
    is at least `least` rows tall. Ground counts even under a wider tree crown. Empty columns give -1.
    """
    h, w = full.shape
    run, longest, found = np.zeros(w, dtype=int), np.zeros(w, dtype=int), np.zeros(w, dtype=bool)
    first, last = np.full(w, -1), np.full(w, -1)
    for i in range(h, -1, -1):  # Upwards. The extra step closes runs that touch the top.
        solid = full[i - 1] if i else np.zeros(w, dtype=bool)
        ended = ~solid & (run > 0) & ~found
        good = ended & ((run >= least) | (i + run == h))
        better = ended & (good | (run > longest))
        first, last = np.where(better, i, first), np.where(better, i + run - 1, last)
        longest, found = np.where(better, run, longest), found | good
        run = np.where(solid, run + 1, 0)
    return first, last


def crest(alpha, el, ppd):
    """Elevation below which a layer hides everything behind it. Stop at the first opening, such as an arch."""
    full = median_filter(alpha > 0.97, 3)[::-1]
    start = full.argmax(0)
    opening = ~full & (np.arange(len(full))[:, None] > start)
    top = np.where(opening.any(0), opening.argmax(0), len(full))
    return np.where(full.any(0), el[0] + (top - 0.5) / ppd, el[0])


def bilinear(a, y, x):
    y, x = np.clip(y, 0, a.shape[0] - 1.001), np.clip(x, 0, a.shape[1] - 1.001)
    i, j = y.astype(int), x.astype(int)
    u, v = y - i, x - j
    return (a[i, j] * (1 - v) + a[i, j + 1] * v) * (1 - u) + (a[i + 1, j] * (1 - v) + a[i + 1, j + 1] * v) * u


class Relief:
    """The crest, the solid line and the foot run straight between mesh columns, so the picture maps exactly.

    `near` is the crest of everything in front. Keep the picture for `hang` degrees below it and `aside` degrees to each
    side, for when the camera moves.
    """

    def __init__(self, name, rgba, depth, az, el, near=None, cols=156, rows=6, edge_rows=3, hang=5., aside=6., quality=90, bias=1.):
        h, w = depth.shape
        self.name, self.rgba, self.az, self.el, self.bias = name, rgba, az, el, bias
        self.ppd = ppd = w / (az[1] - az[0])
        self.x = np.linspace(0, w, cols + 1)
        self.meshes = []
        up = el[1] - (np.arange(h) + 0.5) / ppd
        alpha = rgba[..., 3]

        def spread(values, pick, reach=1.15):
            """The tightest value in the neighbouring cells, for each mesh column."""
            r = int(w / cols * reach)
            return np.array([pick(values[max(0, int(x) - r):int(x) + r + 1]) for x in self.x])

        shown = alpha > 0.015
        top = np.where(shown.any(0), up[shown.argmax(0)], -99.)
        first, last = body(median_filter(alpha > 0.97, 3), 0.35 * ppd)
        some = first >= 0
        high = spread(top, np.max) + 2.5 / ppd
        low = np.full(cols + 1, el[0]) if near is None else np.maximum(el[0], spread(near, np.min, aside * cols / (az[1] - az[0])) - hang)
        foot = spread(np.where(some, up[last], -99.), np.max)
        low = np.where(foot > el[0] + 0.15, np.maximum(low, foot + 0.06), low)
        low = np.minimum(low, high - 0.02)
        solid = np.where(some, up[first] - 0.6 / ppd, top)
        line = np.clip(spread(solid, np.min) - 1.5 / ppd, low, high)

        # Smooth log distance, filled in from the nearest solid pixel.
        far = np.where((alpha > 0.6) & (depth < 1e5), depth, np.nan)
        index = distance_transform_edt(~np.isfinite(far), return_distances=False, return_indices=True)
        self.step = max(1, round(ppd * 0.1))
        self.log = gaussian_filter(median_filter(np.log(far[tuple(index)])[::self.step, ::self.step], 5), 1.4)

        if (line - low).max() > 0.05:
            self.sheet('', low, line, rows, quality, skirt=near is None)
        if (high - line).max() * ppd > 4:
            self.sheet(' edge', np.maximum(line - 0.35, np.minimum(low, line)), high, edge_rows, None, line)

    def sheet(self, tag, low, high, rows, quality, line=None, skirt=False):
        """`line` is the solid line under a broken edge. The edge stands on the depth just below it. A skirt carries the
        lowest row of the picture on down, for a camera above the original eye.
        """
        h, w = self.rgba.shape[:2]
        x, ppd = np.arange(w) + 0.5, self.ppd
        # Store the picture below a gentle roof line. Steep steps in the crest would smear it.
        apart = np.abs(self.x[:, None] - self.x[None]) / ppd
        roof = (high[None] - 0.55 * apart).max(1)
        tall = int(np.ceil((roof - low).max() * ppd)) + 1
        up = np.interp(x, self.x, roof)[None] - (np.arange(tall)[:, None] + 0.5) / ppd
        floor = np.interp(x, self.x, low)[None]
        y = (self.el[1] - up) * ppd - 0.5
        i = np.clip(np.floor(y).astype(int), 0, h - 2)
        t = np.clip(y - i, 0, 1)[..., None]
        cols = np.arange(w)
        rgba = self.rgba.copy()
        rgba[..., :3] *= rgba[..., 3:]
        mixed = rgba[i, cols] * (1 - t) + rgba[i + 1, cols] * t
        alpha = mixed[..., 3]
        rgb = mixed[..., :3] / np.maximum(alpha[..., None], 1e-4)
        inside = up >= floor - 1.5 / ppd
        if line is None:
            rgb = bleed(rgb, inside & (alpha >= 0.5))
            image = Image.fromarray(np.uint8(np.clip(rgb * 255 + 0.5, 0, 255)))
        else:
            faded = alpha * np.clip((up - floor) / 0.3, 0, 1) * inside
            pixels = np.concatenate([bleed(rgb, inside & (alpha >= 0.02)), faded[..., None]], -1)
            pixels = np.uint8(np.clip(pixels * 255 + 0.5, 0, 255))
            pixels[pixels[..., 3] < 3] = 0
            image = quantise(pixels)

        e = high + (low - high) * np.linspace(0, 1, rows + 1)[:, None]
        at = e if line is None else np.minimum(e, line - 0.1)
        distance = np.exp(bilinear(self.log, (self.el[1] - at) * ppd / self.step - 0.5, np.broadcast_to(self.x / self.step - 0.5, e.shape)))
        distance = squeeze(distance) * self.bias * (1 if line is None else 0.9994)
        v = (roof - e) * ppd / tall
        if skirt:
            rows, e, v = rows + 1, np.concatenate([e, low[None] - 14]), np.concatenate([v, v[-1:]])
            distance = np.concatenate([distance, 0.94 * distance[-1:]])
        a, b = np.radians(self.az[0] + self.x / ppd), np.radians(e)
        p = np.stack([distance * np.sin(a) * np.cos(b), distance * np.sin(b), -distance * np.cos(a) * np.cos(b)], -1) + EYE
        uv = np.stack([np.broadcast_to(self.x / w, e.shape), v], -1)
        n = len(self.x)
        k = (np.arange(rows)[:, None] * n + np.arange(n - 1)).ravel()
        faces = np.concatenate([np.stack([k, k + n, k + n + 1], -1), np.stack([k, k + n + 1, k + 1], -1)])
        self.meshes.append((self.name + tag, p.reshape(-1, 3), uv.reshape(-1, 2), faces, image, quality))


def tidy(p, uv, faces):
    """Drop triangles that collapse at stored precision, then the points nothing uses."""
    a, b, c = p.astype('f').astype('d')[faces].transpose(1, 0, 2)
    faces = faces[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-6]
    used, faces = np.unique(faces.ravel(), return_inverse=True)
    return p[used], uv[used], faces.reshape(-1, 3)


def glb(meshes, key):
    """Unlit, textured meshes in one self-contained file. A quality of None marks a PNG with alpha."""
    raw, views, accessors = bytearray(), [], []

    def store(data, **fields):
        views.append(dict(buffer=0, byteOffset=len(raw), byteLength=len(data), **fields))
        raw.extend(data)
        raw.extend(bytes(-len(raw) % 4))
        return len(views) - 1

    def attribute(values, kind='VEC3', **fields):
        index = kind == 'SCALAR'
        values = np.asarray(values, dtype='<u2' if index else '<f4')
        view = store(values.tobytes(), target=34963 if index else 34962)
        accessors.append(dict(bufferView=view, componentType=5123 if index else 5126, type=kind, count=len(values), **fields))
        return len(accessors) - 1

    unlit = 'KHR_materials_unlit'
    doc = dict(asset=dict(version='2.0', copyright='CC0-1.0', generator='Model Kit workshop'), scene=0, scenes=[dict(name=key, nodes=[])],
               nodes=[], meshes=[], accessors=accessors, bufferViews=views, materials=[], images=[], textures=[], extensionsUsed=[unlit],
               samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])
    for i, (name, p, uv, faces, image, quality) in enumerate(meshes):
        p, uv, faces = tidy(p, uv, faces)
        data = BytesIO()
        if isinstance(image, bytes):
            data.write(image)
        elif quality is None:
            image.save(data, 'PNG', optimize=True)
        else:
            image.save(data, 'JPEG', quality=quality, subsampling=0 if quality >= 92 else 2, optimize=True)
        doc['images'].append(dict(name=name, bufferView=store(data.getvalue()), mimeType='image/png' if quality is None else 'image/jpeg'))
        doc['textures'].append(dict(source=i, sampler=0))
        paint = dict(metallicFactor=0., roughnessFactor=1., baseColorTexture=dict(index=i))
        doc['materials'].append(dict(name=name, pbrMetallicRoughness=paint, extensions={unlit: {}}, doubleSided=True,
                                     **(dict(alphaMode='BLEND') if quality is None else {})))
        a, b, c = p[faces].transpose(1, 0, 2)
        normals = np.zeros_like(p)
        for corner in faces.T:
            np.add.at(normals, corner, np.cross(b - a, c - a))
        normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
        stored = p.astype('<f4')
        points = dict(POSITION=attribute(stored, min=stored.min(0).tolist(), max=stored.max(0).tolist()),
                      NORMAL=attribute(normals), TEXCOORD_0=attribute(uv, 'VEC2'))
        doc['meshes'].append(dict(name=name, primitives=[dict(attributes=points, material=i, indices=attribute(faces.ravel(), 'SCALAR'))]))
        doc['nodes'].append(dict(name=name, mesh=i))
        doc['scenes'][0]['nodes'].append(i)
    doc['buffers'] = [dict(byteLength=len(raw))]
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    header = struct.pack('<4sIII4s', b'glTF', 2, len(raw) + len(text) + 28, len(text), b'JSON')
    return header + text + struct.pack('<I4s', len(raw), b'BIN\0') + bytes(raw)

"""Seasonal backdrops from a mountain millpond.

Place the sky at the eye. At the same heading, put the foot of the hills
69.9 m along -Z and 5.68 m below the eye to reproduce the view in Alpine pass.
The textures store the light, including the air between the four ridges.
"""

import json
import struct
from functools import partial
from io import BytesIO

import numpy as np
from build import part

from alpinehill import EYE, paint, timberline
from alpinesky import panorama

SEASONS = ('spring', 'summer', 'autumn', 'winter')
RIDGES = ('Foothills', 'High saddle', 'East peak', 'West peak')
LOOKOUT = dict(position=list(EYE), target=[0, 19.8, -10.1], fov=26)
CLOUD_VIEW = dict(position=[0, 0, 0], target=[0, 27, -100], fov=32)


def sphere(width=96, height=48):
    """Inward-facing triangles, split at the meridian and fanned at the poles."""
    u, v = np.meshgrid(np.linspace(0, 1, width + 1), np.linspace(0, 1, height + 1))
    phi = np.pi * v
    theta = 2 * np.pi * (u - 0.5)
    normals = np.stack((np.sin(theta) * np.sin(phi), np.cos(phi), -np.cos(theta) * np.sin(phi)), axis=-1)
    normals[:, -1] = normals[:, 0]
    normals[0] = (0.0, 1.0, 0.0)
    normals[-1] = (0.0, -1.0, 0.0)
    index = np.arange(u.size).reshape(u.shape)
    a, b, c, d = index[:-1, :-1], index[1:, :-1], index[1:, 1:], index[:-1, 1:]
    tris = np.concatenate(
        [np.stack(t, axis=-1).reshape(-1, 3) for t in [(a[:-1], b[:-1], c[:-1]), (a[1:], c[1:], d[1:])]]
    )
    u[0, :-1] += 0.5 / width
    u[-1, 1:] -= 0.5 / width
    used, indices = np.unique(tris.ravel(), return_inverse=True)
    radial = normals.reshape(-1, 3)[used]
    uv = np.stack((u, v), axis=-1).reshape(-1, 2)[used]
    return 288 * radial, -radial, uv, indices.reshape(-1, 3)


class Backdrop:
    """A named, textured mesh per layer. All images are embedded in the GLB."""

    def __init__(self, season, sky=False):
        self.season = season
        self.sky = sky

    def layers(self):
        if self.sky:
            yield ('Sky', *sphere(), panorama(self.season))
        else:
            for i, name in enumerate(RIDGES):
                yield (name, *paint(i, self.season))
            yield ('Timberline', *timberline(self.season))

    def glb(self, key):
        raw = bytearray()
        views = []
        attributes = []

        def store(data, **fields):
            views.append(dict(buffer=0, byteOffset=len(raw), byteLength=len(data), **fields))
            raw.extend(data)
            raw.extend(bytes(-len(raw) % 4))
            return len(views) - 1

        def attr(array, kind='VEC3', **fields):
            index = kind == 'SCALAR'
            data = np.asarray(array, dtype='<u2' if index else '<f4')
            view = store(data.tobytes(), target=34963 if index else 34962)
            attributes.append(
                dict(
                    bufferView=view,
                    componentType=5123 if index else 5126,
                    type=kind,
                    count=len(data),
                    **fields,
                )
            )
            return len(attributes) - 1

        unlit = 'KHR_materials_unlit'
        scene = dict(name=key, nodes=[])
        doc = dict(
            asset=dict(version='2.0', copyright='CC0-1.0', generator='Model Kit workshop'),
            scene=0,
            scenes=[scene],
            nodes=[],
            meshes=[],
            accessors=attributes,
            bufferViews=views,
            materials=[],
            images=[],
            textures=[],
            extensionsUsed=[unlit],
            samplers=[
                dict(magFilter=9729, minFilter=9987, wrapS=10497 if self.sky else 33071, wrapT=33071)
            ],
        )
        for i, (name, p, normals, uv, triangles, pixels) in enumerate(self.layers()):
            image = BytesIO()
            if self.sky:
                mime = 'image/jpeg'
                pixels.save(image, format='JPEG', quality=97, subsampling=0, optimize=True)
            else:
                mime = 'image/png'
                pixels.save(image, format='PNG', optimize=True)
            doc['images'].append(dict(name=name, bufferView=store(image.getvalue()), mimeType=mime))
            doc['textures'].append(dict(source=i, sampler=0))
            base = dict(metallicFactor=0.0, roughnessFactor=1.0, baseColorTexture=dict(index=i))
            doc['materials'].append(dict(name=name, pbrMetallicRoughness=base, extensions={unlit: {}}))
            if pixels.mode == 'RGBA':
                doc['materials'][-1].update(doubleSided=True, alphaMode='MASK', alphaCutoff=0.42)
            pos = p.astype('<f4')
            attrs = dict(
                POSITION=attr(pos, min=pos.min(0).tolist(), max=pos.max(0).tolist()),
                NORMAL=attr(normals),
                TEXCOORD_0=attr(uv, 'VEC2'),
            )
            prim = dict(attributes=attrs, material=i, indices=attr(triangles.ravel(), 'SCALAR'))
            doc['meshes'].append(dict(name=name, primitives=[prim]))
            doc['nodes'].append(dict(name=name, mesh=i))
            scene['nodes'].append(i)
        doc['buffers'] = [dict(byteLength=len(raw))]
        text = json.dumps(doc, allow_nan=False, separators=(',', ':')).encode()
        text += b' ' * (-len(text) % 4)
        header = struct.pack('<4sIII4s', b'glTF', 2, len(raw) + len(text) + 28, len(text), b'JSON')
        return header + text + struct.pack('<I4s', len(raw), b'BIN\0') + raw


def pair(season):
    return [part('alpine-sky', *EYE, state=season), part('alpine-ranges', state=season)]


def make(add):
    sky = (
        'Pale spring blue with a bank of white cloud. Centre the 288 m radius sphere on the camera and look along −Z. The sky wraps all the way around. Disable shadow casting and set the far clip beyond 288 m.',
        'High summer blue with billowing cumulus and fine wisps overhead.',
        'Long, sunlit clouds at the end of an autumn afternoon.',
        'A pink winter horizon below thin clouds and a violet sky.',
    )
    ranges = (
        'Four mountain ridges with snow in the spring gullies. Place the pivot at the foot of the nearest hill and look along −Z from about 70 m back. The four ridges and sparse timberline are separate meshes.',
        'Blue foothills, bare rock and pockets of snow on the highest faces.',
        'A low amber sun picks out the scree above a rose-coloured valley.',
        'Snow reaches the lowest saddle. The cliffs catch the last pink light.',
    )
    views = (
        'Four ridges below a spring sky. Place the camera at (0, 5.68, 69.9) m, looking towards −Z. Keep the far clip beyond 288 m and turn off shadow casting on the sky.',
        'Summer clouds rise over the exposed rock faces.',
        'The setting sun catches the highest peak above the valley mist.',
        'The snow line drops into the foothills beneath a violet sky.',
    )
    tags = 'alpine landscape environment panorama background backdrop seasonal four-seasons spring summer autumn fall winter '

    def variants(text, sky):
        return [(s, s.title(), text[i], partial(Backdrop, i, sky)) for i, s in enumerate(SEASONS) if i]

    add(
        'alpine-sky',
        'Alpine sky',
        'Backdrops',
        tags + 'sky skies skybox skydome clouds sunset equirectangular 360',
        sky[0],
        partial(Backdrop, 0, True),
        CLOUD_VIEW,
        section='Skies',
        base=('spring', 'Spring'),
        states=variants(sky, True),
    )
    add(
        'alpine-ranges',
        'Alpine mountain ranges',
        'Backdrops',
        tags + 'distant mountains peaks valley ridge ridges snow terrain horizon timberline forest',
        ranges[0],
        partial(Backdrop, 0, False),
        LOOKOUT,
        section='Landscapes',
        base=('spring', 'Spring'),
        states=variants(ranges, False),
    )
    add(
        'alpine-pass',
        'Alpine pass',
        'Backdrops',
        tags + 'skybox sky clouds mountains scenery snow horizon',
        views[0],
        pair('spring'),
        LOOKOUT,
        section='Landscapes',
        states=[(s, s.title(), views[i], *([pair(s)] if i else [])) for i, s in enumerate(SEASONS)],
    )

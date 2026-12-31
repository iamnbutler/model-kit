"""Runs inside Blender. Lights the scene described by scene.json and renders one picture per depth layer."""

import json
import math
import os
import sys

import bpy
from mathutils import Vector
import numpy as np
import OpenImageIO as oiio

HOME = sys.argv[sys.argv.index('--') + 1]
with open(HOME + '/scene.json') as file:
    SPEC = json.load(file)


def load(name):
    return np.load(f'{HOME}/{name}.npy')


def flat(a, kind='f'):
    return np.ascontiguousarray(a, dtype=kind).ravel()


def settings(scene):
    scene.render.engine = 'CYCLES'
    cycles = scene.cycles
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for backend in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == backend
        cycles.device = 'GPU'
        break
    cycles.samples = SPEC['spp']
    cycles.use_adaptive_sampling, cycles.adaptive_threshold = True, 0.015
    cycles.max_bounces, cycles.diffuse_bounces, cycles.glossy_bounces, cycles.transmission_bounces = 5, 3, 3, 4
    cycles.transparent_max_bounces, cycles.sample_clamp_indirect = 16, 6
    cycles.use_denoising, cycles.denoiser, cycles.denoising_quality = True, 'OPENIMAGEDENOISE', 'HIGH'
    cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cycles.pixel_filter_type, cycles.filter_width = 'BLACKMAN_HARRIS', 1.35
    scene.render.film_transparent = scene.render.use_persistent_data = True
    scene.view_settings.view_transform = 'Raw'
    scene.view_layers[0].use_pass_z = True
    out = scene.render.image_settings
    out.media_type, out.file_format, out.color_depth, out.exr_codec = 'MULTI_LAYER_IMAGE', 'OPEN_EXR_MULTILAYER', '32', 'ZIP'


class Nodes:
    """Short calls for wiring a node tree. Arguments are sockets or plain values."""

    def __init__(self, tree):
        self.tree = tree
        tree.nodes.clear()

    def put(self, socket, value):
        if hasattr(value, 'is_linked'):
            self.tree.links.new(value, socket)
        elif value is not None:
            socket.default_value = value

    def add(self, kind, *values, named=None, **props):
        node = self.tree.nodes.new(kind)
        for key, value in props.items():
            setattr(node, key, value)
        for key, value in [*enumerate(values), *(named or {}).items()]:
            self.put(node.inputs[key], value)
        return node

    def __call__(self, kind, *values, **props):
        return self.add(kind, *values, **props).outputs[0]

    def math(self, operation, *values):
        return self('ShaderNodeMath', *values, operation=operation)

    def times(self, a, b):
        return self('ShaderNodeVectorMath', a, b, operation='MULTIPLY')

    def attribute(self, name, kind='GEOMETRY', output='Color'):
        return self.add('ShaderNodeAttribute', attribute_name=name, attribute_type=kind).outputs[output]

    def position(self):
        return self.add('ShaderNodeNewGeometry').outputs['Position']

    def bump(self, heights):
        total = heights[0]
        for h in heights[1:]:
            total = self.math('ADD', total, h)
        return self('ShaderNodeBump', named=dict(Strength=1., Distance=1., Height=total))


def ground(n, p):
    at = n.position()
    waves = [n.math('MULTIPLY', n('ShaderNodeTexNoise', named=dict(Vector=at, Scale=1 / size, Detail=6., Roughness=0.62)), amount)
             for size, amount in p.get('bump', ())]
    return n('ShaderNodeBsdfDiffuse', named=dict(Color=n.attribute('colour'), Roughness=0.9, Normal=n.bump(waves) if waves else None))


def water(n, p):
    at, waves = n.position(), []
    for size, amount, stretch in p.get('waves', ((2.6, 0.030, 2.2), (0.8, 0.008, 1.6))):
        wide = n('ShaderNodeMapping', at, named=dict(Scale=(1 / size, stretch / size, 1)))
        waves.append(n.math('MULTIPLY', n('ShaderNodeTexNoise', named=dict(Vector=wide, Scale=1., Detail=3., Roughness=0.55)), amount))
    return n('ShaderNodeBsdfPrincipled', named={'Base Color': n.attribute('colour'), 'Roughness': p.get('rough', 0.05), 'IOR': 1.333,
                                                'Specular IOR Level': p.get('shine', 0.5), 'Normal': n.bump(waves)})


def kit(n, p):
    """Kit texture times vertex colour. Leaves let some light through. Lit windows vary from room to room."""
    colour, alpha = n.attribute('colour'), None
    if 'texture' in p:
        pixels = load(p['texture'])
        image = bpy.data.images.new('texture', pixels.shape[1], pixels.shape[0], alpha=True)
        image.colorspace_settings.name = 'sRGB'
        image.pixels.foreach_set(flat(pixels[::-1]))
        image.pack()
        picture = n.add('ShaderNodeTexImage', n('ShaderNodeUVMap', uv_map='uv'), image=image)
        colour, alpha = n.times(picture.outputs['Color'], colour), picture.outputs['Alpha']
    colour = n.times(colour, n.attribute('tint', 'INSTANCER'))
    colour = n('ShaderNodeHueSaturation', named=dict(Saturation=p.get('sat', 1.), Value=p.get('value', 1.), Color=colour))
    surface = n('ShaderNodeBsdfDiffuse', colour, 0.7)
    if p.get('thin'):
        surface = n('ShaderNodeMixShader', p['thin'], surface, n('ShaderNodeBsdfTranslucent', n.times(colour, (1.2, 1.3, 0.8))))
    if p.get('lit'):
        edge = p.get('out', 0.40)
        rooms = n('ShaderNodeTexNoise', named=dict(Vector=n.position(), Scale=0.42, Detail=1.))
        on = n('ShaderNodeMapRange', rooms, edge, edge + 0.16, 0.05, 1., interpolation_type='SMOOTHSTEP')
        power = n.math('MULTIPLY', n.math('MULTIPLY', n.attribute('glow', output='Fac'), on), p['lit'])
        surface = n('ShaderNodeAddShader', surface, n('ShaderNodeEmission', (*p.get('lamp', (1., 0.56, 0.20)), 1), power))
    if p.get('cut') is not None and alpha is not None:
        surface = n('ShaderNodeMixShader', n.math('GREATER_THAN', alpha, p['cut']), n('ShaderNodeBsdfTransparent'), surface)
    return surface


def materials():
    made = {}
    for name, p in SPEC['materials'].items():
        made[name] = bpy.data.materials.new(name)
        n = Nodes(made[name].node_tree)
        surface = dict(ground=ground, water=water, kit=kit)[p['kind']](n, p)
        n.add('ShaderNodeOutputMaterial', surface)
    return made


def mesh(d):
    data = bpy.data.meshes.new(d['name'])
    v, f = load(d['v']), load(d['f'])
    data.vertices.add(len(v))
    data.vertices.foreach_set('co', flat(v))
    data.loops.add(f.size)
    data.loops.foreach_set('vertex_index', flat(f, 'i4'))
    data.polygons.add(len(f))
    data.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype='i4'))
    data.polygons.foreach_set('use_smooth', np.ones(len(f), dtype=bool))
    colour = load(d['colour'])
    data.attributes.new('colour', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', flat(np.c_[colour, np.ones(len(colour))]))
    if 'uv' in d:
        uv = load(d['uv'])
        data.attributes.new('uv', 'FLOAT2', 'CORNER').data.foreach_set('vector', flat(np.c_[uv[:, 0], 1 - uv[:, 1]][f.ravel()]))
        data.attributes.new('glow', 'FLOAT', 'FACE').data.foreach_set('value', flat(load(d['glow'])))
        data.polygons.foreach_set('material_index', flat(load(d['slot']), 'i4'))
    data.update(calc_edges=False)
    return data


def scatter(name, model, d):
    """Instances of one model on points that carry their own turn, size and tint."""
    points = bpy.data.meshes.new(name)
    p = load(d['p'])
    points.vertices.add(len(p))
    points.vertices.foreach_set('co', flat(p))
    for key, values in (('turn', d['r']), ('size', d['s']), ('tint', d['t'])):
        points.attributes.new(key, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', flat(load(values)))
    group = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    for way in ('INPUT', 'OUTPUT'):
        group.interface.new_socket('Geometry', in_out=way, socket_type='NodeSocketGeometry')
    n = Nodes(group)
    named = lambda key: n('GeometryNodeInputNamedAttribute', named=dict(Name=key), data_type='FLOAT_VECTOR')
    info = n.add('GeometryNodeObjectInfo', named={'Object': model, 'As Instance': True}, transform_space='ORIGINAL')
    placed = n('GeometryNodeInstanceOnPoints', named=dict(Points=n('NodeGroupInput'), Instance=info.outputs['Geometry'], Scale=named('size'),
                                                         Rotation=n('FunctionNodeEulerToRotation', named('turn'))))
    n.add('NodeGroupOutput', placed)
    thing = bpy.data.objects.new(name, points)
    thing.modifiers.new('scatter', 'NODES').node_group = group
    return thing


def towards(azimuth, elevation):
    a, e = math.radians(azimuth), math.radians(elevation)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()


def lights(scene):
    sky = load(SPEC['sky'])
    image = bpy.data.images.new('sky', sky.shape[1], sky.shape[0], float_buffer=True, is_data=True)
    image.pixels.foreach_set(flat(np.concatenate([sky[::-1], np.ones(sky.shape[:2] + (1,))], -1)))
    image.pack()
    scene.world = world = bpy.data.worlds.new('sky')
    n = Nodes(world.node_tree)
    around = n.add('ShaderNodeTexCoord').outputs['Generated']
    n.add('ShaderNodeOutputWorld', n('ShaderNodeBackground', n('ShaderNodeTexEnvironment', around, image=image), 1.))
    world.cycles.sampling_method, world.cycles.sample_map_resolution = 'MANUAL', 512
    for d in SPEC['suns']:
        light = bpy.data.lights.new('sun', 'SUN')
        light.energy, light.color, light.angle = d['strength'], d['colour'], math.radians(d['size'])
        sun = bpy.data.objects.new('sun', light)
        sun.rotation_euler = towards(d['az'], d['el'])
        scene.collection.objects.link(sun)
    for d in SPEC['lamps']:
        light = bpy.data.lights.new('lamp', 'POINT')
        light.energy, light.color, light.shadow_soft_size = d['power'], d['colour'], d['size']
        for at in load(d['p']):
            lamp = bpy.data.objects.new('lamp', light)
            lamp.location, lamp.visible_camera = at, False
            scene.collection.objects.link(lamp)


def camera(scene):
    d, data = SPEC['camera'], bpy.data.cameras.new('eye')
    eye = scene.camera = bpy.data.objects.new('eye', data)
    scene.collection.objects.link(eye)
    eye.location, data.clip_start, data.clip_end = d['eye'], 0.5, 2e5
    if d['type'] == 'strip':
        data.type, data.panorama_type = 'PANO', 'EQUIRECTANGULAR'
        data.longitude_min, data.longitude_max = map(math.radians, d['az'])
        data.latitude_min, data.latitude_max = map(math.radians, d['el'])
        eye.rotation_euler = math.pi / 2, 0, 0
        size = [round((d[k][1] - d[k][0]) * d['ppd']) for k in ('az', 'el')]
    else:
        data.sensor_fit, data.angle, size = 'VERTICAL', math.radians(d['fov']), d['size']
        eye.rotation_euler = math.pi / 2 + math.radians(d['tilt']), 0, -math.radians(d['yaw'])
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100


def picture(scene, name):
    """Render, then store colour, alpha and distance as one array."""
    scene.render.filepath = path = f'{HOME}/{name}.exr'
    bpy.ops.render.render(write_still=True)
    file, channels, part = oiio.ImageInput.open(path), {}, 0
    while file.seek_subimage(part, 0):
        names = file.spec().channelnames
        pixels = file.read_image(part, 0, 0, len(names), 'float')
        channels.update({key: pixels[..., i] for i, key in enumerate(names)})
        part += 1
    file.close()
    os.remove(path)
    find = lambda end: next(v for k, v in channels.items() if k.endswith(end))
    depth = next(v for k, v in channels.items() if 'Depth.' in k)
    np.save(f'{HOME}/{name}.npy', np.stack([*(find('Combined.' + c) for c in 'RGBA'), depth], -1).astype('f'))


def main():
    for old in list(bpy.data.objects):
        bpy.data.objects.remove(old)
    scene = bpy.context.scene
    settings(scene)
    paint, models, layers = materials(), {}, []
    for d in SPEC['meshes']:
        thing = bpy.data.objects.new(d['name'], mesh(d))
        for key in d['material']:
            thing.data.materials.append(paint[key])
        scene.collection.objects.link(thing)
        if d['layer'] is None:
            models[d['name']] = thing
            thing.hide_render, thing.location = True, (0, 0, -1e5)
        else:
            layers.append((thing, d['layer']))
    for i, d in enumerate(SPEC['scatter']):
        thing = scatter(f'scatter{i}', models[d['of']], d)
        scene.collection.objects.link(thing)
        layers.append((thing, d['layer']))
    lights(scene)
    camera(scene)
    # Things in the other layers still cast shadows, light and reflections.
    for k in SPEC['only']:
        for thing, layer in layers:
            thing.visible_camera = layer >= 0 and (SPEC['merge'] or layer == k)
        picture(scene, f'layer{k}')


main()

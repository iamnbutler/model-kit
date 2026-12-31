"""Read back the saved rig inside Blender. Run from rig.py."""

import json
import sys

import bpy
import numpy as np

source, out = sys.argv[sys.argv.index("--") + 1 :]
if source.endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=source)
    paint = bpy.data.images["T_Player_Paint"]
    assert paint.packed_file and min(paint.size) > 1
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    u = bpy.context.scene.unit_settings
    u.system, u.scale_length = "METRIC", 0.01
    bpy.ops.import_scene.fbx(filepath=source)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ob = next(o for o in bpy.data.objects if o.type == "MESH")
me = ob.data


def flat(m):
    return [round(x, 6) for row in m for x in row]


def many(items, key, n, kind=float):
    a = np.empty(len(items) * n, "f" if kind is float else "i")
    items.foreach_get(key, a)
    return a.reshape(-1, n) if n > 1 else a


groups = [g.name for g in ob.vertex_groups]
weights = [[(groups[g.group], g.weight) for g in v.groups if g.weight > 0] for v in me.vertices]
actions = {}
for act in bpy.data.actions:
    curves = [
        c for layer in act.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves
    ]
    actions[act.name] = sorted(
        [c.data_path, c.array_index, [[*map(float, k.co), k.interpolation] for k in c.keyframe_points]]
        for c in curves
    )
sc = bpy.context.scene
info = dict(
    bones={
        b.name: dict(
            parent=b.parent.name if b.parent else None,
            rest=flat(rig.matrix_world @ b.matrix_local),
            length=round(b.length, 5),
            deform=b.use_deform,
        )
        for b in rig.data.bones
    },
    objects={
        o.name: dict(
            type=o.type,
            parent=o.parent.name if o.parent else None,
            at=flat(o.matrix_world),
            modifiers=[m.type for m in o.modifiers],
        )
        for o in bpy.data.objects
    },
    mesh=me.name,
    materials=[
        dict(
            name=m.name,
            colour=[
                round(x, 6) for x in m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
            ],
        )
        for m in me.materials
    ],
    layers=[u.name for u in me.uv_layers],
    weights=weights,
    actions=actions,
    scene=dict(
        units=sc.unit_settings.system,
        scale=round(sc.unit_settings.scale_length, 6),
        fps=sc.render.fps,
        frames=[sc.frame_start, sc.frame_end],
    ),
)
at = np.array(ob.matrix_world)
points = many(me.vertices, "co", 3) @ at[:3, :3].T + at[:3, 3]
np.savez(
    out,
    points=points,
    corners=many(me.loops, "vertex_index", 1, int),
    sizes=many(me.polygons, "loop_total", 1, int),
    slot=many(me.polygons, "material_index", 1, int),
    uv=many(me.uv_layers[0].uv, "vector", 2),
    normals=many(me.corner_normals, "vector", 3),
    info=json.dumps(info),
)

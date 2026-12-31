"""Make a centimetre-scale Blender skeleton in +Z up, facing -Y. Run from rig.py."""

from pathlib import Path
import json, sys
import bpy, numpy as np
from mathutils import Matrix, Quaternion, Vector

a = sys.argv[sys.argv.index("--") + 1 :]
d = np.load(a[0])
info = json.loads(str(d["info"]))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
u = sc.unit_settings
u.system = "METRIC"
u.scale_length = 0.01
u.length_unit = "CENTIMETERS"
sc.render.fps = 60
sc.frame_start = 0
sc.frame_end = 0
# The skeleton. The exporter and Unreal both treat an object called Armature as no bone of its own.
arm = bpy.data.armatures.new(info["name"])
rig = bpy.data.objects.new("Armature", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
arm.display_type = "STICK"
bpy.ops.object.mode_set(mode="EDIT")
used = set(info["weighted"])
for n, parent, at in info["bones"]:
    b = arm.edit_bones.new(n)
    b.head = at
    b.tail = Vector(at) + Vector((0, 0, 12 if parent is None else 8))
    b.roll = 0
    if parent:
        b.parent = arm.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
for n, *_ in info["bones"]:
    arm.bones[n].use_deform = n in used
# The mesh
me = bpy.data.meshes.new(info["mesh"])
me.from_pydata(d["points"].tolist(), [], d["faces"].tolist())
me.materials.clear()
for n, c in info["materials"]:
    m = bpy.data.materials.new(n)
    m.diffuse_color = (*c, 1)
    m.roughness = 0.9
    m.use_nodes = True
    s = m.node_tree.nodes.get("Principled BSDF")
    s.inputs["Base Color"].default_value = (*c, 1)
    s.inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
me.polygons.foreach_set("material_index", d["slot"].astype("i"))
me.polygons.foreach_set("use_smooth", np.ones(len(d["faces"]), bool))
uv = me.uv_layers.new(name="UVMap")
uv.data.foreach_set("uv", d["uv"].astype("f").ravel())
me.update()
assert not me.validate(verbose=True), "Blender changed the mesh"
me.normals_split_custom_set(d["normals"].tolist())
ob = bpy.data.objects.new(info["mesh"], me)
bpy.context.collection.objects.link(ob)
ob.parent = rig
owner = d["owner"]
for i, (n, *_) in enumerate(info["bones"]):
    if n in used:
        ob.vertex_groups.new(name=n).add(np.flatnonzero(owner == i).tolist(), 1.0, "REPLACE")
ob.modifiers.new("Skeleton", "ARMATURE").object = rig
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
ob.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=a[1],
    use_selection=True,
    add_leaf_bones=False,
    apply_scale_options="FBX_SCALE_UNITS",
    mesh_smooth_type="FACE",
    use_mesh_modifiers=False,
    bake_anim=False,
    use_tspace=False,
    use_custom_props=False,
)
if len(a) > 2:
    # Bake the neutral paint into the editable file. Keep each swatch editable.
    pixels = Path(a[0]).with_name("paint.png").read_bytes()
    paint = bpy.data.images.new("T_Player_Paint", width=1, height=1)
    paint.source = "FILE"
    paint.filepath_raw = "//T_Player_Paint.png"
    paint.pack(data=pixels, data_len=len(pixels))
    for mat in me.materials:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        dye = nodes.get("Principled BSDF").inputs["Base Color"]
        sample = nodes.new("ShaderNodeTexImage")
        sample.image = paint
        sample.location = (-830, 330)
        multiply = nodes.new("ShaderNodeMixRGB")
        multiply.blend_type = "MULTIPLY"
        multiply.location = (-450, 330)
        multiply.inputs[0].default_value = 1
        multiply.inputs[1].default_value = dye.default_value
        links.new(sample.outputs["Color"], multiply.inputs[2])
        links.new(multiply.outputs[0], dye)
    # Save the six poses as independent actions at frame zero.
    for name, bones in info["poses"].items():
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        rig.animation_data_create().action = act
        world = {}
        for n, parent, _ in info["bones"]:
            b = arm.bones[n]
            rest = b.matrix_local
            at, q = bones[n]
            world[n] = (
                Matrix.Translation(at)
                @ Quaternion(q).to_matrix().to_4x4()
                @ rest.to_quaternion().to_matrix().to_4x4()
            )
            basis = (
                rest.inverted()
                @ (b.parent.matrix_local @ world[parent].inverted() if parent else Matrix.Identity(4))
                @ world[n]
            )
            pb = rig.pose.bones[n]
            pb.rotation_quaternion = basis.to_quaternion()
            pb.location = basis.translation
            if n != "root":
                pb.keyframe_insert("rotation_quaternion", frame=0, group=n)
                pb.keyframe_insert("location", frame=0, group=n)
        rig.animation_data_clear()
        for pb in rig.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.objects.active = rig
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=a[2], compress=True, relative_remap=False)

# SPDX-License-Identifier: CC0-1.0
# Render inside a private, imported Godot project. Run with --script res://preview.gd.
extends SceneTree

var stage := SubViewport.new()
var camera := Camera3D.new()
var lights := Node3D.new()


func _initialize() -> void:
	render.call_deferred()


func lamp(direction: Vector3, energy: float, color: String, specular := 0.48) -> DirectionalLight3D:
	var light := DirectionalLight3D.new()
	lights.add_child(light)
	light.look_at(-direction)
	light.light_color = Color(color)
	light.light_energy = energy
	light.light_specular = specular
	return light


func setup(game: bool) -> void:
	for l in lights.get_children():
		l.free()
	var env := Environment.new()
	camera.environment = env
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.ambient_light_color = Color("b9dcff" if game else "fff5ec")
	env.ambient_light_energy = .62 if game else .45
	var sun: DirectionalLight3D
	if game:
		sun = lamp(Vector3.ONE, 1.14, "ffedc7", .32)
		sun.rotation_degrees = Vector3(-51, -132, 0)
	else:
		sun = lamp(Vector3(-.46, .92, .63), .79, "fff3e6")
		lamp(Vector3(2, 3, -5), .32, "e2eeff")
		lamp(Vector3(4, 1, 2), .23, "ffede3")
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 5.0
	sun.shadow_normal_bias = 1.25
	sun.shadow_bias = .04
	sun.shadow_blur = 2


func compose(az: float, el: float, size: float, target: Vector3) -> void:
	var a := deg_to_rad(az)
	var b := deg_to_rad(el)
	camera.size = size
	camera.position = target + 3 * Vector3(sin(a)*cos(b), sin(b), cos(a)*cos(b))
	camera.look_at(target)


func still(label: String, az: float, el: float, size: float, target: Vector3) -> Image:
	compose(az, el, size, target)
	await RenderingServer.frame_post_draw
	var img := stage.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.fix_alpha_edges()
	if not label.is_empty():
		img.resize(1000, 800, Image.INTERPOLATE_LANCZOS)
		assert(img.save_png("res://" + label + "-large.png") == OK)
		img.resize(500, 400, Image.INTERPOLATE_LANCZOS)
		assert(img.save_png("res://" + label + ".png") == OK)
	return img


func play_once(player: AnimationPlayer, fish: bool, target: Vector3) -> void:
	if fish:
		compose(23, 15, 1.14, target)
		for clip in ["swim", "swim", "swim", "nip", "nip"]:
			player.play(clip)
			await player.animation_finished
			await process_frame
	else:
		compose(69, 14, 1.18, target)
		player.play("toll")
		await player.animation_finished


func render() -> void:
	stage.transparent_bg = true
	stage.msaa_3d = Viewport.MSAA_4X
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(stage)
	stage.add_child(camera)
	stage.add_child(lights)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	var live := "--live" in OS.get_cmdline_user_args()
	if live:
		var view := TextureRect.new()
		view.texture = stage.get_texture()
		view.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		root.add_child(view)
		view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		RenderingServer.set_default_clear_color(Color("34787c"))
	for id in ["pike", "buoy", "lit"]:
		var path: String = "res://" + id + ".glb"
		if not ResourceLoader.exists(path):
			continue
		setup(false)
		stage.size = Vector2i(2000, 1600)
		var model := (load(path) as PackedScene).instantiate()
		stage.add_child(model)
		for m in model.find_children("*", "MeshInstance3D", true, false):
			for s in m.mesh.get_surface_count():
				m.get_active_material(s).vertex_color_use_as_albedo = true
		var player := model.find_child("AnimationPlayer", true, false) as AnimationPlayer
		print(id, " ", player.get_animation_list())
		var fish: bool = id == "pike"
		var target := Vector3(0, .133 if fish else .36, 0)
		if live:
			stage.size = Vector2i(1000, 800)
			await play_once(player, fish, target)
			model.queue_free()
			await process_frame
			print("Finished ", id)
			continue
		if fish:
			await still(id, 23, 15, 1.04, target)
		else:
			await still(id, 69, 14, 1.15, target)
		if "--inspect" in OS.get_cmdline_user_args():
			for a in [[0, 0], [90, 0], [205, 38], [310, -33], [1, 89]]:
				await still("%s-%d" % [id, a[0]], a[0], a[1], 1.16, target)
			model.print_tree_pretty()
			if fish:
				player.play("nip")
				player.pause()
				for i in [15, 25]:
					player.seek(i / 100.0, true)
					await still("bite-%d" % i, 9, 7, .66, Vector3(.33, .11, 0))
				player.seek(0, true)
			elif id == "buoy":
				player.play("toll")
				player.pause()
				for i in [135, 390]:
					player.seek(i / 1000.0, true)
					await still("swing-%d" % i, 76, 8, .93, Vector3(0, .38, 0))
				player.seek(0, true)
			setup(true)
			var pond := MeshInstance3D.new()
			stage.add_child(pond)
			pond.mesh = PlaneMesh.new()
			pond.mesh.size = Vector2(8, 8)
			var m := StandardMaterial3D.new()
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.albedo_color = Color("38878dbe")
			pond.material_override = m
			var strip := Image.create_empty(800, 240 if fish else 160, false, Image.FORMAT_RGBA8)
			var game_center := Vector3(0, .08 if fish else .24, 0)
			for row in range(3 if fish else 2):
				var clip: String = ("nip" if row == 2 else "swim") if fish else "toll"
				player.play(clip)
				player.pause()
				var anim := player.get_animation(clip)
				print(clip, " ", anim.length, "s, loop mode ", anim.loop_mode)
				for i in 8:
					player.seek(anim.length * i / 8, true)
					var angle := float(i*45) if row == 0 else (18.0 if fish else 70.0)
					if row == 0 and i == 0:
						await still(id + "-water", angle if fish else 70.0, 56, 1.15, game_center)
					stage.size = Vector2i(100, 80)
					var frame := await still("", angle, 56, 1.32, game_center)
					strip.blit_rect(frame, Rect2i(0, 0, 100, 80), Vector2i(i*100, row*80))
			assert(strip.save_png("res://" + id + "-motion.png") == OK)
			pond.free()
		model.free()
	quit()

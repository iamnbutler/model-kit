# CC0-1.0. Run in a private Godot 4.7 project. See INTAKE.md for commands.
extends SceneTree

var stage := SubViewport.new()
var camera := Camera3D.new()
var water := MeshInstance3D.new()
var live := false
var output := "res://"

func _initialize() -> void:
	run.call_deferred()

func light(toward: Vector3, energy: float, tint: Color) -> void:
	var key := DirectionalLight3D.new()
	stage.add_child(key)
	key.look_at(-toward)
	key.light_energy = energy
	key.light_color = tint

func view_from(az: float, el: float, size := 1.10, center := Vector3(-.12, .04, 0)) -> void:
	var a := deg_to_rad(az)
	var b := deg_to_rad(el)
	camera.size = size
	camera.position = center + Vector3(sin(a)*cos(b), sin(b), cos(a)*cos(b))*2
	camera.look_at(center)

func capture(label: String, thumbnail := false) -> void:
	await RenderingServer.frame_post_draw
	var img := stage.get_texture().get_image()
	if thumbnail:
		img.resize(500, 400, Image.INTERPOLATE_LANCZOS)
		var bounds := img.get_used_rect()
		assert(bounds.position.x > 10 and bounds.position.y > 10)
		assert(bounds.end.x < 490 and bounds.end.y < 390)
		var err := img.save_webp("res://" + label + ".webp", false)
		assert(err == OK)
	else:
		img.resize(1000, 800, Image.INTERPOLATE_LANCZOS)
		var err := img.save_png(output + label + ".png")
		assert(err == OK)

func set_up() -> void:
	if live:
		var panel := SubViewportContainer.new()
		root.add_child(panel)
		panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		panel.stretch = true
		panel.add_child(stage)
	else:
		root.add_child(stage)
		stage.size = Vector2i(2000, 1600)
	stage.transparent_bg = true
	stage.msaa_3d = Viewport.MSAA_4X
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	stage.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.environment = Environment.new()
	camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	camera.environment.ambient_light_color = Color("e8eeff")
	camera.environment.ambient_light_energy = .53
	light(Vector3(3, 6, 3), .84, Color("fff3dd"))
	light(Vector3(1, 1, -4), .57, Color("c8efff"))
	light(Vector3(-4, 2, 1), .30, Color("ffdeab"))
	var plane := PlaneMesh.new()
	plane.size = Vector2(6, 6)
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color("3b989cbc")
	plane.material = mat
	water.mesh = plane
	stage.add_child(water)

func inspect_state(rescue: bool) -> void:
	var path := "res://states/rescue.glb" if rescue else "res://model.glb"
	var model: Node3D = load(path).instantiate()
	stage.add_child(model)
	var player: AnimationPlayer = model.find_child("AnimationPlayer", true, false)
	var clip := player.get_animation("Swim")
	assert(clip.loop_mode == Animation.LOOP_LINEAR and is_equal_approx(clip.length, 3.2))
	var tail: MeshInstance3D = model.find_child("BackAndTail", true, false)
	assert(tail.get_blend_shape_count() == 7)
	for part in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			assert(part.mesh.surface_get_material(i).vertex_color_use_as_albedo)
	var state := "rescue" if rescue else "natural"
	print(state, "  Swim  ", clip.length, " s  ", clip.get_track_count(), " tracks")
	var args := OS.get_cmdline_user_args()
	if live:
		water.visible = not args.has("dry")
		view_from(22, 54)
		player.play("Swim")
		return

	output = "res://proof/" + state + "-"
	water.visible = false
	view_from(62, 30, .69, Vector3(-.102, .031, .004))
	await capture("states/rescue" if rescue else "preview", true)
	await capture("angle")
	view_from(80, 11, .42, Vector3(.28, .1, 0))
	await capture("face")
	view_from(0, 0)
	await capture("profile")
	view_from(0, 89.99)
	await capture("top")
	view_from(22, 54)
	await capture("game")
	player.play("Swim")
	player.pause()
	player.seek(.1, true)
	assert(tail.get_blend_shape_value(0) > .9)
	var paw: MeshInstance3D = model.find_child("RightForePaw", true, false)
	var outstroke := paw.global_position
	player.seek(.5, true)
	assert(paw.global_position.distance_to(outstroke) > .03)
	player.seek(clip.length, true)
	assert(abs(tail.get_blend_shape_value(0)) < .001)
	view_from(22, 54)
	water.visible = true
	for i in (96 if args.has("frames") else 8):
		player.seek(i / 30.0 if args.has("frames") else i * .1, true)
		await capture("pond%03d" % i)
	stage.remove_child(model)
	model.free()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	live = args.has("live")
	set_up()
	if live:
		await inspect_state(not args.has("natural"))
	else:
		DirAccess.make_dir_recursive_absolute("res://proof")
		await inspect_state(false)
		await inspect_state(true)
		quit()

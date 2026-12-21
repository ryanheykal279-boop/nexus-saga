extends SceneTree
## Exercise packed E14 paths in two desktop processes with one isolated profile.
const Prefs = preload("res://e13/prefs.gd")
const Catalog = preload("res://e14/content/catalog.gd")

const Costume = preload("res://e14/render/costume.gd")
const Actor = preload("res://prototype/marisa/MarisaHero_E08.tscn")
const ORIGINAL := "821edaf38cdbea2c4724ff622f745e20534a1ad8b3cb23c0bab3f7b3ec4e84f0"

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if not OS.is_debug_build() or args.size()!=1 or args[0] not in ["save","restore"]:
		quit(1)
		return
	var initial := args[0]=="save"
	if initial == FileAccess.file_exists(Prefs.FILE):
		push_error("Expected a fresh profile for save and an existing profile for restore")
		quit(1)
		return
	var monitor = root.get_node_or_null("E14Monitor")
	assert(monitor != null)
	var result := change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	assert(result == OK)
	await scene_changed
	await process_frame
	await process_frame
	assert(current_scene.route=="splash" and monitor.visible==Prefs.diagnostics)
	assert(Catalog.status("heroes").get("hana")=="offline")
	assert(Catalog.status("heroes").get("marisa")=="offline")
	if initial:
		var actor := Actor.instantiate()
		root.add_child(actor)
		var mesh = load(Costume.PATH)
		assert(mesh.get_meta("source")==ORIGINAL)
		var optimized := Costume.apply(actor)
		assert(optimized and actor.skeleton.get_bone_count()==53)
		var morphs := 0
		var surfaces := 0
		for part: MeshInstance3D in actor.actor.find_children("*","MeshInstance3D",true,false):
			morphs += part.get_blend_shape_count()
			surfaces += part.mesh.get_surface_count()
		print("PACKED Marisa surfaces=",surfaces," morphs=",morphs," bones=",actor.skeleton.get_bone_count())
		assert(morphs==119 and surfaces<245)
		actor.free()
		assert(not Prefs.diagnostics)
		for level in 4:
			Prefs.set_preset(level)
			Prefs.apply(root)
			assert(Prefs.preset==level and not Prefs.customized())
			assert(Engine.max_fps==[30,60,60,60][level])
			assert(is_equal_approx(root.scaling_3d_scale,[0.65,0.8,1.0,1.0][level]))
			assert(root.msaa_3d==[0,0,1,2][level])
		Prefs.set_preset(1)
		Prefs.diagnostics = true
		Prefs.save()
		assert(Prefs.saved)
	else:
		assert(Prefs.preset==1 and Prefs.diagnostics and monitor.visible)
		assert(root.msaa_3d==0 and is_equal_approx(root.scaling_3d_scale,0.8))
		Prefs.diagnostics = false
		await process_frame
		await process_frame
		assert(not monitor.visible)
	unload_current_scene()
	for i in 3:
		await process_frame
	print("E14 PACKED ", args[0], " PASS")
	quit(0)

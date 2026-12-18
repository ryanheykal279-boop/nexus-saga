extends SceneTree
## Check the active Godot project after a fresh import. Skip the same source
## archives as the editor, including the independent Hana experiments.
var files: Array[String] = []
var scenes: Array[String] = []
var failed := false

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	if not ok:
		failed = true
		push_error(label)

func visit(folder: String) -> void:
	for name in DirAccess.get_files_at(folder):
		if name.get_extension() in ["gd","tscn","tres","gdshader","glb","wav","otf","json","svg"]:
			files.append(folder.path_join(name))
	for name in DirAccess.get_directories_at(folder):
		var sub := folder.path_join(name)
		if not name.begins_with(".") and not FileAccess.file_exists(sub.path_join(".gdignore")):
			visit(sub)

func run() -> void:
	var entry: String = ProjectSettings.get_setting("application/run/main_scene")
	check(entry == "res://roster/select.tscn", "Unexpected main scene")
	visit("res://")
	var scripts := 0
	for path in files:
		var item := ResourceLoader.load(path)
		check(item != null, "Cannot load " + path)
		if path.ends_with(".gd"):
			check(item is GDScript and item.can_instantiate(), "Invalid script " + path)
			scripts += 1
		if path.ends_with(".tscn"):
			check(item is PackedScene and item.can_instantiate(), "Invalid scene " + path)
			scenes.append(path)
	for needed in ["lod.gd","lod_v02.gd","safe_cache.gd","shared_cache.gd","roster/hana/safe_lod.gd",
			"game/arena/training.gd","game/combat/fighter.gd","tests/rules_E08.gd","roster/select.gd"]:
		check(files.has("res://".path_join(needed)), "Missing script " + needed)
	check(scenes.has(entry) and scenes.size() == 6 and scripts >= 40, "Incomplete E10 project")
	for path in scenes:
		var err := change_scene_to_file(path)
		check(err == OK, "Cannot open " + path)
		if err != OK:
			continue
		for frame in 8:
			await process_frame
		var active := current_scene != null and current_scene.is_node_ready() and current_scene.scene_file_path == path
		check(active, "Scene never became ready " + path)
		if active and path == entry:
			check(current_scene.name == "HeroSelect" and current_scene.previews.size() == 2, "Hero Select")
		print("Scene ", path, " ready=", active)
	unload_current_scene()
	for frame in 5:
		await process_frame
	print("E10 resources=",files.size()," scripts=",scripts," scenes=",scenes.size()," failed=",failed)
	quit(int(failed))

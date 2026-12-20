extends "res://tests/e13/flow.gd"
## Run with isolated HOME and XDG_DATA_HOME, never a real player's profile.

func write_data(values: Dictionary) -> void:
	var file := FileAccess.open(Prefs.FILE, FileAccess.WRITE)
	file.store_string(JSON.stringify(values))
	file.close()

func run() -> void:
	if FileAccess.file_exists(Prefs.FILE):
		push_error("Use an empty test profile. Existing data has been left untouched.")
		quit(1)
		return
	write_data({"hero":1,"language":2,"muted":true,"msaa":0,"fps":30,"hana":3,"marisa":1,"wins":2})
	Prefs.load_settings()
	check(Prefs.hero == 1 and Words.language == 2 and Prefs.muted and Prefs.matches == 4 and Prefs.wins == 2
		and Prefs.fps == 30 and Prefs.msaa == 0 and Prefs.customized(), "E13 local settings retained")
	write_data({"preset":-1,"scale":999,"msaa":3,"fps":32,"diagnostics":"true","shadows":1.5,"textures":-5,"vfx":true})
	Prefs.load_settings()
	check(not Prefs.diagnostics and Prefs.preset == 2 and not Prefs.customized(), "Reject invalid save values")
	Prefs.set_preset(-1)
	Prefs.set_preset(4)
	check(Prefs.preset == 2, "Invalid presets have no side effects")
	await resize_to(Vector2i(1280,720))
	change_scene_to_file("res://e13/main.tscn")
	await scene_changed
	var app = current_scene
	app.go("graphics")
	await frames(16)
	await visit(app,"graphics")
	await click(app, "scale-")
	for language in 3:
		Words.language = language
		app.page.queue_redraw()
		await frames()
		var valid := true
		for pixels in WINDOWS:
			await resize_to(pixels)
			valid = valid and page_bounds(app) and app.page.hits.size() == 24
		check(valid, "Graphics actions inside 4 safe areas for locale " + str(language))
	await resize_to(Vector2i(1280,720))
	await click(app, "diag1")
	await click(app, "motion1")
	for i in 4:
		await click(app, "preset" + str(i))
		var valid := Prefs.preset == i and not Prefs.customized() and Prefs.diagnostics and Prefs.reduced
		valid = valid and Engine.max_fps == [30,60,60,60][i] and root.msaa_3d == [0,0,1,2][i]
		valid = valid and is_equal_approx(root.scaling_3d_scale, [0.65,0.80,1.0,1.0][i])
		valid = valid and Prefs.shadows == i and Prefs.detail == i and Prefs.vfx == i and Prefs.textures == i
		check(valid, "Touch preset " + str(i) + " applies scaling, AA, FPS and quality independently of motion and diagnostics")
		Prefs.set_preset((i+1)%4)
		Prefs.load_settings()
		check(Prefs.preset == i and not Prefs.customized(), "Restore preset " + str(i))
	await click(app, "scale-")
	await click(app, "shadow-")
	await click(app, "texture-")
	await click(app, "texture-")
	await click(app, "detail-")
	await click(app, "detail-")
	await click(app, "detail-")
	await click(app, "vfx-")
	await click(app, "vfx+")
	await click(app, "cap30")
	await click(app, "msaa1")
	Prefs.set_preset(0)
	Prefs.diagnostics = false
	Prefs.load_settings()
	check(Prefs.customized() and Prefs.preset == 3 and Prefs.diagnostics and Prefs.reduced and Prefs.saved,
		"Restore manual overrides and diagnostics")
	check(Prefs.shadows == 2 and Prefs.textures == 1 and Prefs.detail == 0 and Prefs.vfx == 3
		and Prefs.fps == 30 and Prefs.msaa == 1 and is_equal_approx(Prefs.resolution, 0.9), "Restore all individual fields")
	check(not app.page.hits.has("detail-") and not app.page.hits.has("vfx+"), "Level steppers stop at boundaries")
	await click(app, "diag0")
	await click(app, "preset3")
	Prefs.load_settings()
	check(not Prefs.diagnostics and not Prefs.customized(), "Turn off overlay and restore Ultra defaults")
	print("E14 GRAPHICS PASS checks=", checks)
	quit(0)

extends SceneTree
## Render the live game from the F5 entry point. No model or material edits.
func _initialize() -> void:
	run.call_deferred()

func tap(code: int) -> void:
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.pressed = pressed
		Input.parse_input_event(ev)
		Input.flush_buffered_events()

func snap(label: String) -> void:
	await RenderingServer.frame_post_draw
	var path := OS.get_cmdline_user_args()[0].path_join(label + ".png")
	var image := root.get_texture().get_image()
	if image.save_png(path) != OK:
		quit(1)
	print(label, " ", image.get_size())

func settle() -> void:
	for i in 6:
		await process_frame

func run() -> void:
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await settle()
	await snap("hero_select")
	tap(KEY_ENTER)
	await settle()
	await snap("hana_arena")
	tap(KEY_2)
	await settle()
	await snap("hana_three_quarter")
	tap(KEY_3)
	await settle()
	await snap("hana_close")
	tap(KEY_TAB)
	await settle()
	tap(KEY_2)
	await process_frame
	await snap("select_marisa")
	tap(KEY_ENTER)
	await settle()
	await snap("marisa_arena")
	tap(KEY_2)
	await settle()
	await snap("marisa_three_quarter")
	tap(KEY_3)
	await settle()
	await snap("marisa_close")
	tap(KEY_1)
	tap(KEY_T)
	tap(KEY_T)
	var pointer := InputEventMouseButton.new()
	pointer.button_index = MOUSE_BUTTON_LEFT
	pointer.position = current_scene.bridge.camera.unproject_position(Vector3(0.5, 0.06, -0.4))
	pointer.pressed = true
	root.push_input(pointer,true)
	pointer.pressed = false
	root.push_input(pointer,true)
	tap(KEY_R)
	await settle()
	var game = current_scene.bridge.game
	while game.tick < 200 and game.pending.size() > 0:
		await physics_frame
	await settle()
	await snap("marisa_ultimate")
	tap(KEY_G)
	await settle()
	tap(KEY_T)
	tap(KEY_Q)
	for i in 31:
		await physics_frame
	await snap("marisa_trap")
	tap(KEY_SHIFT)
	await settle()
	await snap("marisa_feint")
	tap(KEY_G)
	await settle()
	tap(KEY_SPACE)
	await settle()
	await snap("marisa_basic")
	for i in 25:
		await physics_frame
	tap(KEY_E)
	for i in 44:
		await physics_frame
	await snap("marisa_dynamite")
	quit()

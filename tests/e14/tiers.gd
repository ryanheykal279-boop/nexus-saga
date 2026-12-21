extends "res://tests/e14/audit.gd"
## Render one active Carnival with the four actual presets. No edits to sim timers.
func snap(name:String) -> void:
	for j in 4: await RenderingServer.frame_post_draw
	var pixels:=root.get_texture().get_image()
	assert(pixels.save_png(out.path_join(name+".png"))==OK)
	print(name," size=",root.size," draws=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		" primitives=",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
		" textures=",Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)," video=",Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	User.load_settings()
	User.apply(root)
	print(RenderingServer.get_video_adapter_name())
	await load_match("marisa")
	advance(105)
	for i in 258: sim.step(0.05,Vector2.ZERO)
	follow(Vector2(6.1,-11.3))
	drag(4,Vector2(-6.1,-0.7))
	release()
	advance(19)
	await snap("horn")
	advance(47)
	frame_at(Vector2(2.7,-12.0),15.0)
	var t:float=sim.age
	for i in 4:
		User.set_preset(i)
		scene.apply_graphics()
		scene.actors.sync(sim,cam,0.0)
		scene.effects.update(0)
		scene.ui.queue_redraw()
		assert(sim.age==t and scene.effects.quality==i and scene.wild._detail==i)
		assert(scene.map.noise_atlas.get_width()==[128,192,288,384][i])
		assert(root.msaa_3d==[0,0,1,2][i])
		print("preset=",i," scale=",root.scaling_3d_scale," MSAA=",root.msaa_3d," atlas=",scene.map.noise_atlas.get_width()," camera=",cam.transform," time=",sim.age)
		await snap(["low","medium","high","ultra"][i])
	User.diagnostics=true
	await snap("diagnostics")
	User.diagnostics=false
	User.set_preset(2)
	User.apply(root)
	change_scene_to_file("res://e13/main.tscn")
	await scene_changed
	var app=current_scene
	app.go("graphics")
	await snap("settings")
	app.go("loading")
	app.choose(1)
	app.go("lobby")
	await snap("lobby")
	unload_current_scene()
	for i in 4: await process_frame
	print("PRESET REVIEW PASS")
	quit()

extends SceneTree
var folder: String
func _initialize() -> void:
	run.call_deferred()

func shot(id: String) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	assert(img.save_png(folder+"/"+id+".png")==OK)

func run() -> void:
	folder = OS.get_cmdline_user_args()[0]
	for variant in ["marisa","hana"]:
		change_scene_to_file("res://e11/"+variant+".tscn")
		await scene_changed
		var s = current_scene
		s.set_physics_process(false)
		var w = s.sim
		w.spawn_left = 0.8
		await shot(variant+"_spawn")
		w.spawn_left = 0
		if s.jester:
			w.hero.p = Vector2(-3,2)
			s.camera.follow(w.hero.p,1,false)
			for i in 330:
				w.step(0.05,Vector2.ZERO)
			await shot("river")
			s.leave(true)
			await scene_changed
			s = current_scene
			s.set_physics_process(false)
			w = s.sim
			w.spawn_left = 0
		w.hero.p = Vector2(11,0) if s.jester else Vector2(-8,-10)
		s.camera.follow(w.hero.p,1.0,false)
		w.step(0.02,Vector2.ZERO)
		if s.jester:
			for i in 3:
				w.add_unit(["siege","ranged","melee"][i],1,Vector2(16-i*1.4,1-i))
			s.pad.last = s.ui.button(2)+Vector2(70,-20)
			w.aim.begin(w,2,0,s.ui.button(2))
			w.aim.update(w,0,s.pad.last)
		else:
			for c in w.camps:
				c.timer = 0
			w.step(0.02,Vector2.ZERO)
		await shot(variant)
		w.hurt(w.cores[1],9999,w.hero)
		s.finale = 0.71
		s.camera.follow(w.cores[1].p,1,false)
		await shot(variant+"_break")
		s.finale = 2
		await shot(variant+"_victory")
	quit()

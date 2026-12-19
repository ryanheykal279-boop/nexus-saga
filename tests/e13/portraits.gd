extends SceneTree
const Hana := preload("res://roster/hana/display.gd")
const Marisa := preload("res://prototype/marisa/MarisaHero_E08.tscn")
func _initialize():
	run.call_deferred()
func run():
	for i in 2:
		var v := SubViewport.new()
		v.size = Vector2i(384,384)
		v.own_world_3d = true
		v.transparent_bg = true
		v.msaa_3d = Viewport.MSAA_4X
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(v)
		var cam := Camera3D.new()
		v.add_child(cam)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 0.545 if i == 0 else 0.963
		cam.position = Vector3(0,1.494 if i == 0 else 1.85,6)
		cam.current = true
		if i == 0:
			var display := Hana.new()
			if display.attach(v):
				display.control.manual(2)
				display.actor.rotation.y = 0.38
		else:
			var hero = Marisa.instantiate()
			v.add_child(hero)
			hero.get_node("Selection").hide()
			hero.actor.rotation.y = -0.31
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		v.get_texture().get_image().save_png("res://e13/portraits/%s.png" % ["hana","marisa"][i])
		v.free()
	quit()

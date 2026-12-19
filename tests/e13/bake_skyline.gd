extends SceneTree
## Bake only the static silhouettes. The weather, hero, aureole and UI remain live.
func _initialize() -> void:
	bake.call_deferred()

func bake() -> void:
	var view:=SubViewport.new()
	view.size=Vector2i(2048,1024)
	view.disable_3d=true
	view.transparent_bg=true
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var horizon = preload("res://e13/stage/horizon.gd").new()
	view.add_child(horizon)
	horizon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var pixels:=view.get_texture().get_image()
	assert(pixels.get_size()==view.size)
	# Preserve the premultiplied render for the matching CanvasItemMaterial.
	var err:=pixels.save_png("res://e13/stage/skyline.png")
	view.free()
	quit(err)

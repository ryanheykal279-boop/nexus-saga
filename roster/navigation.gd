extends CanvasLayer
## Shared exit consumes its own click before either hero reads the ground.
var button := Button.new()
var leaving := false

func _ready() -> void:
	layer = 8
	var is_marisa := get_parent().has_node("Marisa")
	button.text = "‹  Hero   Tab"
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", 14)
	button.add_theme_color_override("font_color", Color("ffe1a0"))
	for state in ["normal", "hover", "pressed"]:
		var style := StyleBoxFlat.new()
		style.bg_color = Color("102139ef") if state == "normal" else Color("244668")
		style.border_color = Color("e6c992")
		style.set_border_width_all(1)
		style.set_corner_radius_all(6)
		button.add_theme_stylebox_override(state, style)
	add_child(button)
	button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	button.size = Vector2(105, 35)
	button.position = Vector2(get_viewport().get_visible_rect().size.x - (390 if is_marisa else 293), 19 if is_marisa else 34)
	button.pressed.connect(back)

func back() -> void:
	if leaving:
		return
	leaving = true
	get_viewport().set_input_as_handled()
	get_tree().call_deferred("change_scene_to_file", "res://roster/select.tscn")

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_TAB:
			back()
		elif event.keycode == KEY_G and get_parent().has_node("Marisa") and get_parent().arena.winner != -1:
			get_parent().restart_match()
	elif (event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT)) and event.pressed and button.get_global_rect().has_point(event.position):
		back()

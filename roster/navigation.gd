extends CanvasLayer
## Consume navigation presses before either arena interprets them as a target.
const Fit := preload("res://roster/safe_area.gd")
var button := Button.new()
var extra: Array[Button] = []
var leaving := false
var marisa := false
var hud: Control
var last_safe := Rect2()
var refresh := 0.0
var shown_view := -1
var framed := false

func _ready() -> void:
	layer = 8
	marisa = get_parent().has_node("Marisa")
	hud = get_parent().get_node("Marisa/HUD") if marisa else get_parent().arena.hud
	_style(button, "‹  Hero   Tab")
	if not marisa:
		hud.roster_controls = true
		for label in ["G   Reset","1   MOBA","2   ¾","3   Dekat"]:
			var item := Button.new()
			_style(item, label)
			extra.append(item)
	get_viewport().size_changed.connect(_layout.call_deferred)
	_layout()

func _style(item: Button, title: String) -> void:
	item.text = title
	item.focus_mode = Control.FOCUS_NONE
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	item.add_theme_font_size_override("font_size", 15)
	item.add_theme_color_override("font_color", Color("ffe1a0"))
	var style := StyleBoxFlat.new()
	style.bg_color = Color("102139ef")
	style.border_color = Color("e6c992")
	style.set_border_width_all(1)
	style.set_corner_radius_all(6)
	item.add_theme_stylebox_override("normal", style)
	add_child(item)

# In three-quarter view, share horizontal space with the selected opponent.
# An orthographic offset keeps the same camera axes for movement and aiming.
func _frame_duel(delta: float) -> void:
	var room = get_parent()
	var camera: Camera3D = room.arena.camera
	var mode: int = room.bridge.view if marisa else room.view
	if mode != 1:
		if framed:
			camera.h_offset = 0
		framed = false
		return
	var hero: Vector3 = room.arena.hero.position
	var other := hero
	if marisa:
		var goal: Vector2 = room.bridge.goal()
		other = Vector3(goal.x,0,goal.y)
	else:
		var targets: Array = room.arena.hero.enemies_in_range(room.arena.units,8)
		if not targets.is_empty():
			other = targets.front().position
	var right := camera.global_basis.x
	var center := clampf(right.dot(other-hero)*0.5,-2.45,3.25)
	var offset := center-right.dot(camera.global_position-hero)
	if marisa:
		offset *= 1.0-room.bridge.look_ahead
	camera.h_offset = lerpf(camera.h_offset,offset,1.0-exp(-9*delta)) if framed else offset
	framed = true

func _process(delta: float) -> void:
	_frame_duel(delta)
	if not marisa and shown_view != get_parent().view:
		shown_view = get_parent().view
		for i in 3:
			var item := extra[i+1]
			var style: StyleBoxFlat = item.get_theme_stylebox("normal")
			style.bg_color = Color("59ffe1") if i == shown_view else Color("102139ef")
			item.add_theme_color_override("font_color", Color("102139") if i == shown_view else Color("ffe1a0"))
	refresh -= delta
	if refresh <= 0.0:
		refresh = 0.35
		_layout()

func _layout() -> void:
	Fit.fit(get_window())
	var safe := Fit.visible(get_window())
	if last_safe == safe:
		return
	if last_safe.has_area() and marisa:
		hud.release_all()
	last_safe = safe
	hud.set_anchors_preset(Control.PRESET_TOP_LEFT)
	hud.position = safe.position
	hud.size = safe.size
	button.size = Vector2(106, 44)
	button.position = safe.position + Vector2(safe.size.x - (391 if marisa else 293), 14 if marisa else 29)
	if not marisa:
		extra[0].size = Vector2(100,44)
		extra[0].position = safe.position+Vector2(safe.size.x-402,29)
		for i in 3:
			extra[i+1].size = Vector2(104,46)
			extra[i+1].position = safe.position+Vector2(safe.size.x/2-160+108*i,14)

func back() -> void:
	if not leaving:
		leaving = true
		get_viewport().set_input_as_handled()
		get_tree().call_deferred("change_scene_to_file", "res://roster/select.tscn")

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_TAB:
			back()
		elif event.keycode == KEY_G and marisa and get_parent().arena.winner != -1:
			get_parent().restart_match()
		return
	if not (event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT)):
		return
	if not event.pressed or event.canceled:
		return
	if button.get_global_rect().has_point(event.position):
		back()
		return
	for i in extra.size():
		if extra[i].get_global_rect().has_point(event.position):
			get_viewport().set_input_as_handled()
			var key := InputEventKey.new()
			key.keycode = KEY_G if i == 0 else KEY_1 + i - 1
			key.pressed = true
			get_parent()._unhandled_key_input(key)
			return

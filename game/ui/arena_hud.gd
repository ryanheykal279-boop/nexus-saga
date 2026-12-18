class_name ArenaHud
extends Control

signal toggle_pause
signal restart

const FONT := preload("res://assets/fonts/arena.otf")
const INK := Color("102039")
const PANEL := Color("0d1c33eb")
const GOLD := Color("efd19a")
const ICE := Color("aafff6")
const AZURE := Color("39e6d6")
const CORAL := Color("ff6577")
const PALETTE := [Color("ffc679"), Color("6ef7f2"), Color("a7bcff"), Color("80ffaf")]
const MOUSE := 99

var match_state: Node
var controls := ArenaControls.new()
var copy := ArenaText.new()
var numbers: Array[Dictionary] = []
var notice := ""
var timeout := 0.0
var roster_controls := false

func _ready() -> void:
	controls.viewport = size
	resized.connect(_resize)
	var locale := OS.get_locale_language()
	copy.language = {"ja": 2, "en": 1}.get(locale, 0)

func _resize() -> void:
	controls.viewport = size
	controls.reset()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		controls.reset()
		if is_node_ready() and not match_state.paused:
			toggle_pause.emit()

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.pressed and not event.canceled:
			_press(event.index, event.position - position)
		else:
			controls.release(event.index)
	elif event is InputEventScreenDrag:
		controls.drag(event.index, event.position - position)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_press(MOUSE, event.position - position)
		else:
			controls.release(MOUSE)
	elif event is InputEventMouseMotion:
		controls.drag(MOUSE, event.position - position)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ESCAPE, KEY_P: toggle_pause.emit()
			KEY_L: copy.cycle()
			KEY_R:
				if match_state.winner != -1:
					restart.emit()
			KEY_Q, KEY_E, KEY_F:
				if not match_state.paused and match_state.winner == -1:
					controls.requests.append([KEY_Q, KEY_E, KEY_F].find(event.keycode) + 1)

func _press(id: int, point: Vector2) -> void:
	if point.distance_to(Vector2(size.x-132, 52)) < 42:
		copy.cycle()
	elif match_state.winner != -1 or match_state.paused:
		if _dialog_button().has_point(point):
			if match_state.paused:
				toggle_pause.emit()
			else:
				restart.emit()
	elif point.distance_to(Vector2(size.x-52,52)) <= 36:
		toggle_pause.emit()
	elif match_state.hero.health > 0:
		controls.press(id, point)

func add_number(unit: Fighter, amount: int) -> void:
	numbers.append({"point": unit.position, "amount": amount, "age": 0.0})

func warn(key: String) -> void:
	notice = key
	timeout = 0.85

func _process(delta: float) -> void:
	if not match_state.paused:
		timeout -= delta
		for i in range(numbers.size()-1, -1, -1):
			numbers[i].age += delta
			if numbers[i].age > 0.75:
				numbers.remove_at(i)
	queue_redraw()

func _label(point: Vector2, value: String, pixels: int, color := Color.WHITE, shadow := false) -> void:
	var width := FONT.get_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels).x
	var baseline := (point + Vector2(-width / 2, pixels * 0.365)).round()
	if shadow:
		draw_string_outline(FONT, baseline, value, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels, 5, INK)
	draw_string(FONT, baseline, value, HORIZONTAL_ALIGNMENT_LEFT, -1, pixels, color)

func _line(a: Vector2, b: Vector2, color: Color, width := 2.0) -> void:
	draw_line(a, b, color, width, true)

func _ring(center: Vector2, radius: float, color: Color, width := 2.0) -> void:
	draw_arc(center, radius, 0, TAU, 80, color, width, true)

func _diamond(center: Vector2, w: float, h: float, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array([center + Vector2(0,-h), center + Vector2(w,0),
		center + Vector2(0,h), center + Vector2(-w,0)]), color)

func _panel(center: Vector2, w: float, h: float, fill := PANEL, border := GOLD) -> void:
	var points := PackedVector2Array()
	for corner in [Vector2(-1,-1), Vector2(1,-1), Vector2(1,1), Vector2(-1,1)]:
		var edge: Vector2 = center + corner * Vector2(w/2, h/2)
		var inset := minf(10, h*0.22)
		var a := Vector2(corner.x * inset, 0)
		var b := Vector2(0, corner.y * inset)
		points.append(edge - (b if corner.x*corner.y > 0 else a))
		points.append(edge - (a if corner.x*corner.y > 0 else b))
	draw_colored_polygon(points, fill)
	points.append(points[0])
	draw_polyline(points, border, 1.5, true)

func _draw() -> void:
	if not is_instance_valid(match_state):
		return
	var center := size * 0.5
	_draw_target()
	_draw_headers()
	for unit in match_state.units:
		if unit.health > 0:
			_health(unit)
	for item in numbers:
		var p: Vector2 = match_state.camera.unproject_position(item.point + Vector3.UP * 2.3) - position
		p += Vector2(54, -item.age * 86.0)
		_label(p, "%+d" % item.amount, 24, Color("94ffc3") if item.amount > 0 else Color("ffedc1"), true)
	_draw_controls()
	if match_state.winner != -1 or match_state.paused:
		_draw_dialog()
	elif match_state.hero.health == 0:
		var seconds := ceili(match_state.respawning.get(match_state.hero, 0))
		_panel(center, 310, 64)
		_label(center, "%s  %d" % [copy.label("respawn"), seconds], 25)
	elif timeout > 0:
		_label(center + Vector2(0, 110), copy.label(notice), 22, Color.WHITE, true)

func _draw_target() -> void:
	var hero: Fighter = match_state.hero
	if hero.health <= 0 or match_state.paused or match_state.winner != -1:
		return
	var reach: float = hero.slots[0].reach
	var camera: Camera3D = match_state.camera
	if controls.attacking():
		var edge := PackedVector2Array()
		for i in 81:
			var spoke := Vector2.from_angle(TAU*i/80)*reach
			edge.append(camera.unproject_position(hero.position+Vector3(spoke.x,0.12,spoke.y))-position)
		draw_polyline(edge,Color(INK,0.5),5,true)
		draw_polyline(edge,Color(ICE,0.85),2.5,true)
	# The same sort and range test used by Fighter.activate for Strike.
	var candidates := hero.enemies_in_range(match_state.units,reach)
	if candidates.is_empty():
		return
	var center := camera.unproject_position(candidates[0].position+Vector3.UP*0.12)-position
	for i in 4:
		var angle := i*PI/2
		draw_arc(center,35,angle-0.34,angle+0.34,12,INK,5,true)
		draw_arc(center,35,angle-0.34,angle+0.34,12,GOLD if controls.attacking() else CORAL,3,true)

func _draw_headers() -> void:
	_panel(Vector2(160,52), 270, 68)
	_diamond(Vector2(62,52), 20, 27, GOLD)
	_diamond(Vector2(62,52), 16, 22, INK)
	_diamond(Vector2(62,52), 8, 14, AZURE)
	_label(Vector2(185,39), "NEXUS SAGA", 22, GOLD)
	_label(Vector2(185,65), ("Hana   /   " if roster_controls else "") + copy.label("arena"), 15, ICE)
	var mid := Vector2(size.x/2, 83 if roster_controls else 45)
	_panel(mid, 320, 32)
	for side in [-1,1]:
		var tint := AZURE if side == -1 else CORAL
		var unit: Fighter = match_state.home if side == -1 else match_state.enemy_base
		var ratio := float(unit.health) / unit.max_health
		var initial := mid + Vector2(40*side,0)
		_line(initial, initial + Vector2(side*108,0), Color("38435c"), 8)
		if ratio > 0:
			_line(initial, initial + Vector2(side*108*ratio,0), tint, 8)
	var seconds := int(match_state.clock)
	_label(mid, "%02d:%02d" % [seconds/60, seconds%60], 16, GOLD)
	if match_state.clock < 6 and not controls.attacking():
		_label(mid+Vector2(0,36), copy.label("objective"), 17, Color.WHITE, true)
	var language := Vector2(size.x-132,52)
	_panel(language, 80, 56)
	_label(language, copy.LANGUAGES[copy.language], 18, GOLD)
	var pause := Vector2(size.x-52,52)
	_panel(pause, 56, 56)
	for offset in [-5,5]:
		_line(pause+Vector2(offset,-10), pause+Vector2(offset,10), GOLD, 5)

func _health(unit: Fighter) -> void:
	var pos: Vector2 = match_state.camera.unproject_position(unit.position + Vector3.UP * (4.3 if unit.is_base else 2.8)) - position
	if pos.x < 68 or pos.x > size.x - 68 or pos.y < 114:
		return
	var ally := unit.team == Fighter.Team.AZURE
	var color := AZURE if ally else CORAL
	var title := "base" if unit.is_base else ("player" if ally else "enemy")
	_label(pos+Vector2(0,-20), copy.label(title), 17, Color.WHITE, true)
	draw_rect(Rect2(pos - Vector2(63,7), Vector2(126,14)), INK)
	draw_rect(Rect2(pos - Vector2(60,4), Vector2(120.0 * unit.health / unit.max_health,8)), color)
	for mark in range(1,6):
		_line(pos+Vector2(mark*20-60,-4),pos+Vector2(mark*20-60,0),INK,1)

func _draw_controls() -> void:
	var stick := controls.center()
	draw_circle(stick, 103, Color("0d284765"))
	_ring(stick, 102, Color("e8ffffa8"), 2)
	_ring(stick, 75, Color("deffff65"), 1.4)
	for i in 4:
		var axis := Vector2.from_angle(PI * 0.5 * i)
		var a := stick + axis * 93
		for side in [-1,1]:
			_line(a, a - axis * 9 + axis.orthogonal()*side*8, ICE, 3)
	var knob := stick + controls.stick * 81
	draw_circle(knob, 43, Color("182c4abf"))
	_ring(knob, 42, ICE, 2.5)
	_diamond(knob, 13, 16, AZURE)
	_diamond(knob, 8, 10, INK)
	for index in 4:
		var pos := controls.action_pos(index)
		var radius := controls.radius(index)
		var tint: Color = PALETTE[index]
		var cooldown: float = match_state.hero.remaining[index]
		draw_circle(pos+Vector2(0,5), radius+3, Color("14213875"))
		draw_circle(pos, radius, INK)
		_ring(pos, radius-1, GOLD if index == 0 else tint, 3)
		draw_circle(pos, radius-8, INK.lerp(tint, 0.22))
		_ring(pos, radius-9, Color(tint, 0.65), 1.5)
		_icon(index, pos, tint)
		if cooldown > 0:
			draw_circle(pos, radius-4, Color("071527c9"))
			var fraction: float = cooldown / match_state.hero.slots[index].cooldown
			draw_arc(pos, radius-5, -PI/2, TAU*fraction-PI/2, 64, tint, 5, true)
			_label(pos, "%.1f" % cooldown, 22)
		var tag := pos + Vector2(0,radius-3)
		var title: String = copy.label("skills").split("/")[index].strip_edges()
		if index > 0:
			title = ["","Q","E","F"][index]+"  "+title
		_panel(tag,105,28,INK,tint)
		_label(tag,title,15,tint)
	var hero: Fighter = match_state.hero
	var mid := Vector2(size.x*0.5, size.y-50)
	_panel(mid, 340, 44)
	draw_rect(Rect2(mid-Vector2(158,11), Vector2(316.0*hero.health/hero.max_health,22)), Color("148585"))
	_label(mid, "%d / %d" % [hero.health,hero.max_health], 17, Color.WHITE, true)

func _icon(index: int, p: Vector2, tint: Color) -> void:
	match index:
		0:
			for side in [-1, 1]:
				var direction := Vector2(side,-1).normalized()
				var normal := direction.orthogonal()
				var tip := p+direction*58
				var grip := p-direction*25
				draw_colored_polygon(PackedVector2Array([tip, tip-direction*18+normal*9,
					grip+normal*7,grip-normal*7,tip-direction*18-normal*9]), tint)
				_line(tip,grip,Color.WHITE,2)
				_line(grip-normal*18,grip+normal*18,GOLD,6)
				_line(grip,grip-direction*21,tint,7)
		1:
			for i in 8:
				var axis := Vector2.from_angle(i*PI/4)
				var outer := 33 if i%2 == 0 else 25
				draw_colored_polygon(PackedVector2Array([p+axis*outer, p+axis*9+axis.orthogonal()*5,
					p+axis*9-axis.orthogonal()*5]), tint)
			_diamond(p,8,8,Color.WHITE)
		2:
			for x in [-19, 0]:
				var start := p+Vector2(x,0)
				draw_polyline(PackedVector2Array([start+Vector2(-2,-20), start+Vector2(18,0),
					start+Vector2(-2,20)]),tint,8,true)
		3:
			_line(p-Vector2(21,0),p+Vector2(21,0),tint,12)
			_line(p-Vector2(0,21),p+Vector2(0,21),tint,12)
			_ring(p,30,tint,2)

func _dialog_button() -> Rect2:
	return Rect2(size/2+Vector2(-129, 41), Vector2(258,60))

func _draw_dialog() -> void:
	var middle := size/2
	draw_rect(Rect2(Vector2.ZERO, size),Color("08172aad"))
	_panel(middle, 570, 270)
	var title := "pause" if match_state.paused else ("won" if match_state.winner == Fighter.Team.AZURE else "lost")
	_label(middle+Vector2(0,-72),copy.label(title),36,GOLD)
	_label(middle+Vector2(0,-10),copy.label("skills"),20)
	_panel(_dialog_button().get_center(),258,60,Color("1b5364"))
	_label(_dialog_button().get_center(),copy.label("resume" if match_state.paused else "again"),22)

extends Control
## Preview-only overlay. Positions are in logical viewport pixels.
const INK := Color("141632ed")
const GOLD := Color("f5cf8b")
const AQUA := Color("65ffe4")
const PAPER := Color("fff8ec")
const CLIPS := [&"BasicAttack", &"SkillCast1", &"HitReaction", &"DeathFall", &"Reset"]
const KEYS := ["SPACE", "Q", "H", "K", "R"]
const TITLES := ["Serang", "Skill 1", "Terkena", "Jatuh", "Pulih"]
const VIEWS := ["1   MOBA", "2   ¾", "3   Dekat"]
@onready var scene = get_parent()
@onready var hero = scene.get_node("Hero")
var pointer := -2
var font := ThemeDB.fallback_font

func pivot() -> Vector2:
	return Vector2(105, size.y - 110)

func tab(i: int) -> Rect2:
	return Rect2(size.x - 302 + 93 * i, 22, 90, 36)

func button(i: int) -> Rect2:
	return Rect2(size.x - 510 + 98 * i, size.y - 86, 91, 62)

func caption(text: String, pos: Vector2, px: int, color: Color, outline := 0) -> void:
	var start := (pos - Vector2(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x * 0.5, -px * 0.34)).round()
	if outline:
		draw_string_outline(font, start, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, outline, INK)
	draw_string(font, start, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)

func panel(r: Rect2, fill: Color, edge: Color, n := 7.0) -> void:
	var a := r.position
	var b := r.end
	var p := PackedVector2Array([a+Vector2(n,0), Vector2(b.x-n,a.y), Vector2(b.x,a.y+n),
		b-Vector2(0,n), b-Vector2(n,0), Vector2(a.x+n,b.y), Vector2(a.x,b.y-n), a+Vector2(0,n)])
	draw_colored_polygon(p,fill)
	p.append(p[0])
	draw_polyline(p,edge,1.5,true)

func _process(_delta: float) -> void:
	queue_redraw()

func _draw() -> void:
	panel(Rect2(22,19,201,56),INK,GOLD,10)
	var jewel := PackedVector2Array([Vector2(51,29),Vector2(63,47),Vector2(51,65),Vector2(39,47),Vector2(51,29)])
	draw_polyline(jewel,GOLD,2.0,true)
	draw_colored_polygon(PackedVector2Array([Vector2(51,36),Vector2(57,47),Vector2(51,58),Vector2(45,47)]),AQUA)
	caption("NEXUS SAGA",Vector2(142,37),18,GOLD)
	caption("Arena latihan   /   E07",Vector2(142,58),12,PAPER)
	for i in 3:
		var active: bool = i == scene.view
		panel(tab(i), AQUA if active else INK, AQUA if active else GOLD)
		caption(VIEWS[i],tab(i).get_center(),14,INK if active else PAPER)
	if scene.view != 2:
		var anchor: Vector3 = hero.global_position + Vector3.UP * 2.5
		if hero.state == &"DeathFall":
			var spine: Vector3 = hero.skeleton.to_global(hero.skeleton.get_bone_global_pose(hero.skeleton.find_bone("Chest")).origin)
			anchor = spine + Vector3.UP * 1.0
		var top: Vector2 = scene.camera.unproject_position(anchor)
		top.y -= 17.0
		caption("Marisa",top-Vector2(0,17),17,PAPER,5)
		draw_rect(Rect2(top-Vector2(53,6),Vector2(106,12)),INK)
		draw_rect(Rect2(top-Vector2(50,3),Vector2(100,6)),AQUA)
		for i in range(-2,3):
			draw_line(top+Vector2(20*i,-3),top+Vector2(20*i,3),Color("13315c99"),1.5)
	var p := pivot()
	draw_circle(p,68,Color("14163294"),true,-1,true)
	draw_circle(p,68,Color("ffdf9dc9"),false,2,true)
	for i in 8:
		var d := Vector2.RIGHT.rotated(PI*i/4.0)
		var tip := p + d * 59
		var side := d.orthogonal()*4
		draw_colored_polygon(PackedVector2Array([tip,tip-d*7+side,tip-d*7-side]),PAPER)
	var grip: Vector2 = p + hero.stick * 46
	draw_circle(grip,28,INK,true,-1,true)
	draw_circle(grip,26,AQUA,false,2,true)
	caption("WASD",grip,12,PAPER)
	caption("Shift  ·  Lari",p+Vector2(0,85),14,PAPER,4)
	for i in CLIPS.size():
		var r := button(i)
		var active: bool = hero.state == CLIPS[i]
		var accent := GOLD if i < 2 else Color("cbc3e7")
		panel(r,AQUA if active else INK,AQUA if active else accent,10)
		caption(KEYS[i],r.get_center()-Vector2(0,12),13,INK if active else accent)
		caption(TITLES[i],r.get_center()+Vector2(0,10),16,INK if active else PAPER)

func press(pos: Vector2, id: int, down: bool) -> void:
	if not down:
		if id == pointer:
			pointer = -2
			hero.stick = Vector2.ZERO
		return
	if pos.distance_to(pivot()) < 78 and pointer == -2:
		pointer = id
		drag(pos,id)
	for i in 3:
		if tab(i).has_point(pos):
			scene.set_view(i)
	for i in CLIPS.size():
		if button(i).has_point(pos):
			hero.command(CLIPS[i])

func drag(pos: Vector2, id: int) -> void:
	if pointer == id:
		hero.stick = ((pos-pivot())/61.0).limit_length()

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		press(event.position,event.index,event.pressed)
	elif event is InputEventScreenDrag:
		drag(event.position,event.index)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		press(event.position,-1,event.pressed)
	elif event is InputEventMouseMotion:
		drag(event.position,-1)

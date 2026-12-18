extends Control
## Two isolated transparent 3D previews. No arena controller reads menu input.
const Fit := preload("res://roster/safe_area.gd")
const Display := preload("res://roster/hana/display.gd")
const MODEL := preload("res://prototype/marisa/MarisaHero_E08.tscn")
const NAMES := ["Hana", "Marisa"]
const SUBTITLES := ["Harimau Malaya", "The Trickster Jester"]
const MATCHES := ["res://roster/hana/play.tscn", "res://roster/marisa/play.tscn"]
const GOLD := Color("ffd992")
const ICE := Color("a3b9cf")
const INK := Color("0b152c")
const ACCENTS := [Color("63ffe2"),Color("efa1ff")]
const R = Rect2(0,0,1280,720)
const START = Rect2(457,585,366,62)
var picked := 0
var hover := -1
var entering := false
var previews := []
var hana := Display.new()
var strong := FontVariation.new()
var regular := ThemeDB.fallback_font
var marisa

func _ready() -> void:
	Fit.fit(get_window())
	strong.base_font = regular
	strong.variation_embolden = 0.78
	var background := ColorRect.new()
	background.mouse_filter = MOUSE_FILTER_IGNORE
	background.material = ShaderMaterial.new()
	background.material.shader = preload("res://roster/sky.gdshader")
	background.show_behind_parent = true
	add_child(background)
	background.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for i in 2:
		var view := SubViewport.new()
		view.size = Vector2i(800, 690)
		view.own_world_3d = true
		view.transparent_bg = true
		view.gui_disable_input = true
		view.msaa_3d = Viewport.MSAA_2X
		add_child(view)
		var cam := Camera3D.new()
		view.add_child(cam)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 1.90 if i == 0 else 2.56
		cam.position = Vector3(0,0.86 if i == 0 else 1.16,6)
		cam.current = true
		if i == 0:
			if hana.attach(view):
				hana.control.manual(2)
				hana.actor.rotation.y = 0.32
			view.render_target_update_mode = SubViewport.UPDATE_ONCE
		else:
			marisa = MODEL.instantiate()
			view.add_child(marisa)
			marisa.get_node("Selection").hide()
			marisa.actor.rotation.y = -0.26
		previews.append(view.get_texture())
	resized.connect(queue_redraw)
	queue_redraw()

func _origin() -> Vector2:
	return (Fit.visible(get_window()).get_center() - R.size * 0.5).round()

func card(i: int) -> Rect2:
	return Rect2(206+448*i,126,420,432)

func activate() -> void:
	if entering:
		return
	entering = true
	get_tree().call_deferred("change_scene_to_file", MATCHES[picked])

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_LEFT, KEY_A, KEY_1: picked = 0
			KEY_RIGHT, KEY_D, KEY_2: picked = 1
			KEY_TAB: picked = 1-picked
			KEY_ENTER, KEY_KP_ENTER, KEY_SPACE: activate()
			_: return
	elif event is InputEventMouseMotion or event is InputEventScreenTouch or event is InputEventMouseButton:
		var p: Vector2 = event.position - _origin()
		hover = -1
		for i in 2:
			if card(i).has_point(p):
				hover = i
		if START.has_point(p):
			hover = 2
		mouse_default_cursor_shape = CURSOR_POINTING_HAND if hover >= 0 else CURSOR_ARROW
		if (event is InputEventScreenTouch and not event.canceled) or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT):
			if event.pressed:
				if hover == 2:
					activate()
				elif hover >= 0:
					picked = hover
	else:
		return
	get_viewport().set_input_as_handled()
	queue_redraw()

func text_at(title: String, pos: Vector2, px: int, tint: Color, bold := false) -> void:
	var font: Font = strong if bold else regular
	var width := font.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	draw_string(font, (pos+Vector2(-width/2,px*0.35)).round(), title, HORIZONTAL_ALIGNMENT_LEFT,-1,px,tint)

func shape(r: Rect2, cut: float, color: Color, edge: Color, width := 1.0) -> void:
	var a := r.position
	var b := r.end
	var path := PackedVector2Array([a+Vector2(cut,0),Vector2(b.x-cut,a.y),Vector2(b.x,a.y+cut),
		b-Vector2(0,cut),b-Vector2(cut,0),Vector2(a.x+cut,b.y),Vector2(a.x,b.y-cut),a+Vector2(0,cut)])
	draw_colored_polygon(path,color)
	path.append(path[0])
	draw_polyline(path,edge,width,true)

func diamond(at: Vector2, radius: float, color: Color, ratio := 1.0) -> void:
	draw_colored_polygon(PackedVector2Array([at+Vector2.UP*radius,at+Vector2.RIGHT*radius*ratio,
		at+Vector2.DOWN*radius,at+Vector2.LEFT*radius*ratio]), color)

func star(at: Vector2, s: float, tint: Color) -> void:
	diamond(at,s,tint,0.18)
	diamond(at,s*0.20,tint,4.0)

func panel(i: int) -> void:
	var r := card(i)
	var accent: Color = ACCENTS[i]
	var on := picked == i
	var rim := GOLD if on else (accent if hover == i else Color(accent,0.45))
	var center := r.get_center() - Vector2(0,39)
	var x := center.x
	shape(r.grow(5),23,Color("0a1025c0"),Color(rim,0.42 if on else 0.09))
	shape(r,19,Color("0c2336") if i==0 else Color("291a45"),rim,2.6 if on else 1.3)
	for j in 60:
		draw_circle(center,173-j*2,Color(accent,0.012))
	for radius in [141,150,162]:
		draw_arc(center,radius,0,TAU,128,Color(accent,0.35 if radius==150 else 0.15),1.2,true)
	for j in 32:
		var p := Vector2.from_angle(j*PI/16.0)
		draw_line(center+p*150,center+p*(162 if j%4==0 else 155),Color(accent,0.5),1.3,true)
		if j%4==0:
			diamond(center+p*150,4.5,accent)
	for j in 2:
		var a := 0.5*PI*j+0.25*PI
		draw_line(center+Vector2.from_angle(a)*156,center-Vector2.from_angle(a)*156,Color(accent,0.21),1.2,true)
	draw_set_transform(_origin()+Vector2(x,454),0,Vector2(1,0.15))
	draw_circle(Vector2.ZERO,142,Color("091026aa"))
	for rad in [112,141]:
		draw_arc(Vector2.ZERO,rad,0,TAU,100,Color(accent,0.6),5,true)
	draw_set_transform(_origin(),0,Vector2.ONE)
	for pos in [Vector2(-160,77),Vector2(127,-86),Vector2(-119,-105),Vector2(169,31)]:
		star(center+pos,6.8,Color(accent,0.9))
	draw_texture_rect(previews[i],Rect2(center-Vector2(200,172.5),Vector2(400,345)),false)
	var tag := r.position + Vector2(33,34)
	diamond(tag,18,rim)
	diamond(tag,15,INK)
	if on:
		draw_polyline(PackedVector2Array([tag+Vector2(-7,0),tag+Vector2(-2,5),tag+Vector2(7,-5)]),GOLD,2.7,true)
	draw_line(Vector2(x-190,477),Vector2(x+190,477),Color(accent,0.36),1.0)
	diamond(Vector2(x,477),4,rim)
	text_at(NAMES[i],Vector2(x,504),31,Color.WHITE,true)
	text_at(SUBTITLES[i],Vector2(x,536),16,accent)

func _draw() -> void:
	draw_set_transform(_origin(),0,Vector2.ONE)
	var rand := RandomNumberGenerator.new()
	rand.seed = 1905
	for i in 156:
		var p := Vector2(rand.randf_range(-360,1640),rand.randf_range(-140,880))
		star(p,rand.randf_range(1.5,5),Color(GOLD,rand.randf_range(0.18,0.60)))
	for sign_x in [-1,1]:
		var p := Vector2(640+sign_x*128,41)
		draw_line(p,p+Vector2(156*sign_x,0),Color(GOLD,0.55),1)
		diamond(p,5,GOLD)
		star(p+Vector2(170*sign_x,0),9,GOLD)
	text_at("N E X U S    S A G A",Vector2(640,41),18,GOLD,true)
	text_at("Pilih Hero",Vector2(640,83),41,Color("f5f7ff"),true)
	for i in 2:
		panel(i)
	shape(START.grow(4),16,INK,Color(GOLD,0.65))
	shape(START,12,Color("fff1b5") if hover==2 else GOLD,Color("ffeecb"),2)
	text_at("Main sebagai "+NAMES[picked],Vector2(626,615),21,INK,true)
	draw_polyline([Vector2(784,608),Vector2(792,616),Vector2(784,624)],INK,2.7,true)
	text_at("Ketik kad hero dan tekan Main      •      1 / 2   Pilih      Enter   Main      Tab   Kembali",Vector2(640,684),15,ICE)

extends "res://e12/ui/chrome.gd"
const Display := preload("res://roster/hana/display.gd")
const MODEL := preload("res://prototype/marisa/MarisaHero_E08.tscn")
const ACCENTS := [BLUE,PLUM]
const R := Rect2(0,0,1280,720)
const START := Rect2(457,586,366,61)
const LANG := Rect2(1060,30,161,50)
const HELP := Rect2(59,30,161,50)
const BACK := Rect2(510,561,260,58)
var picked := 0
var hover := -1
var entering := false
var help := false
var previews := []
var hana := Display.new()
var marisa
var age := 0.0

func _ready() -> void:
	var background := ColorRect.new()
	background.mouse_filter = MOUSE_FILTER_IGNORE
	background.material = ShaderMaterial.new()
	background.material.shader = preload("res://e12/ui/vault.gdshader")
	background.show_behind_parent = true
	add_child(background)
	background.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for i in 2:
		var view := SubViewport.new()
		view.size = Vector2i(864, 776)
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

func _process(dt: float) -> void:
	age += dt
	queue_redraw()

func card(i: int) -> Rect2:
	return Rect2(165+492*i,114,458,443)

func activate() -> void:
	if entering:
		return
	entering = true
	get_tree().call_deferred("change_scene_to_file","res://e12/marisa.tscn" if picked==1 else "res://e12/hana.tscn")

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_L:
			Words.cycle()
		elif event.keycode==KEY_H or help:
			help = not help
		else:
			match event.keycode:
				KEY_LEFT, KEY_A, KEY_1: picked = 0
				KEY_RIGHT, KEY_D, KEY_2: picked = 1
				KEY_TAB: picked = 1-picked
				KEY_ENTER, KEY_KP_ENTER, KEY_SPACE: activate()
				_: return
	elif event is InputEventMouseMotion or event is InputEventScreenTouch or event is InputEventMouseButton:
		var p: Vector2 = event.position - (size-R.size)*0.5
		hover = -1
		var regions := [BACK] if help else [card(0),card(1),START,LANG,HELP]
		for i in regions.size():
			if regions[i].has_point(p):
				hover = i
		mouse_default_cursor_shape = CURSOR_POINTING_HAND if hover>=0 else CURSOR_ARROW
		if (event is InputEventScreenTouch and not event.canceled) or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT):
			if event.pressed:
				if help:
					help = false
				else:
					match hover:
						0,1: picked = hover
						2: activate()
						3: Words.cycle()
						4: help = true
	else:
		return
	get_viewport().set_input_as_handled()

func portal(i: int) -> void:
	var r := card(i)
	var tint: Color = ACCENTS[i]
	var on := picked==i
	var rim: Color = GOLD if on else (tint if hover==i else tint.darkened(0.42))
	var p := r.get_center()-Vector2(0,40)
	var x := p.x
	panel(r.grow(5),Color("080c1bb0"),Color(rim,0.5),32,0)
	panel(r,Color("06182d") if i==0 else Color("180e2a"),rim,27,0.055,2.2 if on else 1.2)
	aura(p,187,Color(tint,0.52 if on else 0.35))
	for rad in [149,159,170]:
		draw_arc(p,rad,0,TAU,100,Color(tint,0.35 if rad==159 else 0.18),1.3,true)
	for j in 48:
		var a := j*TAU/48+age*0.04
		var dir := Vector2.from_angle(a)
		draw_line(p+dir*159,p+dir*(170 if j%4==0 else 163),Color(tint,0.6),1.5,true)
		if j%4==0:
			diamond(p+dir*149,4,tint)
			draw_line(p+dir*149,p+Vector2.from_angle(a+PI/3)*149,Color(tint,0.19),1,true)
	for side in [-1,1]:
		var h := Vector2(x+side*212,295)
		draw_line(h+Vector2.UP*139,h+Vector2.DOWN*140,Color(rim,0.55),1,true)
		diamond(h,24,rim,0.24)
		diamond(h,16,INK,0.24)
		star(h,6,WHITE)
		for k in [-1,1]:
			diamond(h+Vector2(0,k*92),10,rim,0.36)
	var floor_at := Vector2(x,462)
	draw_set_transform((size-R.size)/2+floor_at,0,Vector2(1,0.105))
	draw_circle(Vector2.ZERO,178,INK)
	for rad in [128,144,176]:
		draw_arc(Vector2.ZERO,rad,0,TAU,100,Color(tint,0.48),8,true)
	draw_set_transform((size-R.size)/2,0,Vector2.ONE)
	for j in 43:
		var t := fmod(103*j+age*15,320.0)
		var pos := floor_at+Vector2(192*sin(j*16.0+t*0.002),-t)
		star(pos,1.5+4.0*absf(sin(j*2.2)),Color(tint,sin(t*PI/320)*0.85))
	draw_texture_rect(previews[i],Rect2(floor_at-Vector2(205,351),Vector2(410,369)),false)
	var tag := r.position+Vector2(42,40)
	diamond(tag,21,rim,1)
	diamond(tag,18,INK,1)
	if on:
		draw_polyline([tag+Vector2(-9,0),tag+Vector2(-3,6),tag+Vector2(9,-7)],GOLD,3,true)
	else:
		label(str(i+1),tag,15,rim)
	wings(Vector2(x,501),97,85,rim)
	label(txt("hana" if i==0 else "marisa").to_upper(),Vector2(x,500),32,WHITE,true,true)
	label(txt("tiger" if i==0 else "trickster"),Vector2(x,534),17,tint)

func instructions() -> void:
	draw_rect(Rect2((R.size-size)/2,size),Color("010619d8"))
	panel(Rect2(197,60,886,600),INK,GOLD,34)
	label(txt("controls"),Vector2(640,113),33,GOLD,true,true)
	label(txt("goal"),Vector2(640,166),20)
	var rows := [["move","stick","W A S D"],["attack","hold","Space"],["lock","tap","click"],
		["skills","drag","Q   E   F"+("   R" if picked==1 else "")],["cancel","outside","Esc"],
		["mode",txt("auto")+" / "+txt("manual"),"T"],["menu","","Tab"],["replay","replay","G"]]
	for i in rows.size():
		var y := 221+i*41
		draw_line(Vector2(266,y-20),Vector2(1014,y-20),Color(STEEL,0.21))
		for col in 3:
			var at := Vector2([359,640,916][col],y)
			if rows[i][col]=="":
				menu_icon(at)
			else:
				label(txt(rows[i][col]),at,17,[GOLD,WHITE,BLUE][col])
	cta(BACK,txt("back"),hover==0)

func _draw() -> void:
	draw_set_transform((size-R.size)/2,0,Vector2.ONE)
	var rand := RandomNumberGenerator.new()
	rand.seed = 1905
	for j in 145:
		star(Vector2(rand.randf_range(-360,1640),rand.randf_range(-140,465)),rand.randf_range(1.5,5),Color(WHITE,rand.randf_range(0.2,0.68)))
	for i in 2:
		portal(i)
	wings(Vector2(640,28),114,144)
	label("N E X U S    S A G A",Vector2(640,28),17,GOLD,true,true)
	label(txt("select"),Vector2(640,69),39,WHITE,true,true)
	for i in 2:
		var r := LANG if i==0 else HELP
		panel(r,INK,GOLD if hover==3+i else EDGE,12)
		var a := r.get_center()-Vector2(50,0)
		draw_arc(a,11,0,TAU,32,GOLD,1.5,true)
		if i==0:
			draw_line(a+Vector2(-11,0),a+Vector2(11,0),GOLD,1.5,true)
			diamond(a,11,GOLD,0.5)
			diamond(a,9,INK,0.43)
		else:
			label("?",a,16,GOLD)
		label(Words.LANGUAGES[Words.language] if i==0 else txt("controls"),r.get_center()+Vector2(16,0),17)
	cta(START,txt("play")%txt("hana" if picked==0 else "marisa"),hover==2)
	label(txt("goal" if OS.has_feature("mobile") else "hint"),Vector2(640,689),16,STEEL)
	if help:
		instructions()

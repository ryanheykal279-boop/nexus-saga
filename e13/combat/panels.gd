extends "res://e12/hud.gd"
## Pause and match-end overlays share the live scores and the match portrait.
const Score = preload("res://e13/combat/score.gd")
const Copy = preload("res://e13/combat/copy.gd")
const Prefs = preload("res://e13/prefs.gd")
const Sans = preload("res://e13/fonts/Sans.otf")
const Serif = preload("res://e13/fonts/Serif.otf")
const PORTRAITS = [preload("res://e13/portraits/hana.png"),preload("res://e13/portraits/marisa.png")]
const PAUSE_ACTIONS := ["resume","settings","replay","menu","main"]
const NAVY := Color("061227f4")
const SUN := Color("f1ca83")
const ICE := Color("63e7f5")
const ROSE := Color("ed91e8")
var area := Rect2()
var pointer := Vector2(-100,-100)

func txt(key: String) -> String:
	return Copy.get_text(key)

func label(s: String,p: Vector2,px := 17,c := WHITE,shadow := true,serif := false) -> void:
	var font: Font = Serif if serif else Sans
	var at := (p+Vector2(-font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x/2,px*0.355)).round()
	if shadow:
		draw_string_outline(font,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,4,SHADOW)
	draw_string(font,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,c)

func width(s: String,px: int) -> float:
	return Sans.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x

func _input(e: InputEvent) -> void:
	if scene.overlay or scene.changing:
		return
	if e is InputEventMouseMotion:
		pointer = e.position
	if not get_tree().paused:
		return
	# Match inherits PAUSABLE. Only this HUD (and the settings shell) stays awake.
	get_viewport().set_input_as_handled()
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_P,KEY_ESCAPE,KEY_ENTER: scene.pause_game(false)
			KEY_C: scene.settings()
			KEY_G: scene.leave(true)
			KEY_TAB: scene.leave(false)
			KEY_L:
				Words.cycle()
				Prefs.save()
	elif (e is InputEventScreenTouch and e.pressed and not e.canceled) or \
			(e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT):
		for id in PAUSE_ACTIONS:
			if pause_button(id).has_point(e.position):
				scene.menu_choice(id)
				return

func pause_button(id: String) -> Rect2:
	var i := PAUSE_ACTIONS.find(id)
	var p := area.get_center()+Vector2(-219,-72)
	if i==0:
		return Rect2(p,Vector2(438,66))
	return Rect2(p+Vector2(227*((i-1)%2),86+79*int((i-1)*0.5)),Vector2(211,62))

func result_button(restart: bool) -> Rect2:
	return Rect2(area.get_center()+Vector2(-346 if restart else -104,128),Vector2(226 if restart else 214,62))

func main_button() -> Rect2:
	return Rect2(area.get_center()+Vector2(126,128),Vector2(220,62))

func action_button(box: Rect2,id: String,primary := false) -> void:
	var hot := box.has_point(pointer)
	if primary:
		cta(box,txt(id),hot)
	else:
		panel(box,Color("133047") if hot else Color("0b1c35"),ICE if hot else Color(SUN,0.6),12)
		label(txt(id),box.get_center(),21,WHITE if hot else GOLD)

func portrait(box: Rect2) -> void:
	panel(box,Color("080f23"),Color(accent,0.74),5,0.12)
	aura(box.get_center(),box.size.x*0.62,Color(accent,0.5))
	draw_texture_rect(PORTRAITS[int(scene.jester)],box.grow(-2),false)

func paused_panel() -> void:
	var p := area.get_center()
	draw_rect(Rect2(Vector2.ZERO,size),Color("020717b8"))
	var box := Rect2(p-Vector2(268,231),Vector2(536,462))
	panel(box.grow(5),SHADOW,Color(SUN,0.5),26)
	panel(box,NAVY,SUN,23,0.07)
	aura(p-Vector2(0,175),158,Color(accent,0.23))
	wings(p-Vector2(0,176),99,100,SUN)
	label(txt("pause").to_upper(),p-Vector2(0,176),38,GOLD,true,true)
	label("%s   ·   %s   ·   %s %d"%[txt(hero_name),clock_text(),txt("wave"),w.wave],p-Vector2(0,121),21)
	for id in PAUSE_ACTIONS:
		action_button(pause_button(id),id,id=="resume")
	star(p+Vector2(0,203),10,SUN)

func result() -> void:
	var p := area.get_center()
	var c := GOLD if w.won else RED
	var elapsed: float = scene.finale-1.85
	var t := 1.0 if Prefs.reduced else smoothstep(0,0.53,elapsed)
	draw_rect(Rect2(Vector2.ZERO,size),Color("030919",0.52+t*0.28))
	var box := Rect2(p-Vector2(399,236),Vector2(798,472))
	panel(box.grow(7),SHADOW,Color(c,0.60),40)
	panel(box,NAVY,c,35,0.08,2)
	var crest := p-Vector2(0,229)
	aura(crest,181,Color(c,0.37))
	for radius_px in [56,66,71]:
		draw_arc(crest,radius_px,0,TAU,72,Color(c,0.74),1.3,true)
	for i in 20:
		var angle := i*TAU/20+(1-t)*0.9
		var pt := crest+Vector2.from_angle(angle)*66
		star(pt,9 if i%5==0 else 4,c)
	wings(crest,86,125*t,c)
	draw_circle(crest,54,INK)
	glyph("Q" if w.won else ("A" if scene.jester else "tide"),crest,43)
	label(txt("won" if w.won else "lost").to_upper(),p-Vector2(0,129+12*(1-t)),51,c,true,true)
	label(txt("broken" if w.won else "fallen"),p-Vector2(0,77),20)
	for team in 2:
		var side := team*2-1
		var at := p+Vector2(225*side,-7)
		var color: Color = TEAM[team]
		label(txt("azure" if team==0 else "crimson"),at-Vector2(0,23),20,color)
		label(str(Score.towers(w,team)),at+Vector2(0,12),31,WHITE,true,true)
		bar(at+Vector2(0,41),166,9,Score.core(w,team),color,4)
		diamond(at+Vector2(92*side,41),8,color)
	label(txt("towers"),p-Vector2(0,11),18,STEEL)
	label(txt("crystal"),p+Vector2(0,32),18,STEEL)
	var summary := "%s   ·   %s   ·   %s %d   ·   %s %d"%[txt(hero_name),clock_text(),
			txt("wave"),w.wave,txt("deaths"),scene.deaths]
	portrait(Rect2(p+Vector2(-width(summary,19)*0.5-32,56),Vector2(50,50)))
	label(summary,p+Vector2(32,81),19)
	action_button(result_button(true),"replay",true)
	action_button(result_button(false),"menu")
	action_button(main_button(),"main")
	if Prefs.reduced:
		return
	for side in [-1,1]:
		for i in 17:
			var phase := fposmod(i*0.326+elapsed*0.14,1.0)
			var at := p+Vector2(side*(423+116*absf(sin(i*3.9+phase))),229-phase*469)
			star(at,3+7*absf(sin(i*5.2)),Color(c,sin(PI*phase)))

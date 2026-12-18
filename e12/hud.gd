extends "res://e12/ui/world.gd"
## Match controls share their hit geometry with the touch and mouse handlers.
const GLYPHS := {
	"A":preload("res://e12/ui/mask.svg"),"Q":preload("res://e12/ui/crown.svg"),
	"E":preload("res://e12/ui/cards.svg"),"F":preload("res://e12/ui/mirror.svg"),
	"R":preload("res://e12/ui/horn.svg"),"P":preload("res://e12/ui/pulse.svg"),
	"S":preload("res://e12/ui/step.svg"),"H":preload("res://e12/ui/restore.svg"),
	"tide":preload("res://e12/ui/tide.svg")
}
const INKS := {
	"A":Color("8f511e"),"Q":Color("932768"),"E":Color("bd322f"),"F":Color("6333a4"),
	"R":Color("931c51"),"P":Color("3764ad"),"S":Color("125e93"),"H":Color("14857e"),
	"tide":Color("16799a")
}
const BUTTON_OFFSETS := [Vector2(124,118),Vector2(312,98),Vector2(302,232),Vector2(211,337),Vector2(83,402)]
const MAP_SCALE := 2.42
var hero_name := ""

func _ready() -> void:
	w = scene.sim
	hero_name = "marisa" if scene.jester else "hana"
	accent = PLUM if scene.jester else BLUE
	mouse_filter = MOUSE_FILTER_IGNORE
	w.feedback.connect(feedback)
	resized.connect(update_inset)
	update_inset()

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_L:
		Words.cycle()

func _process(dt: float) -> void:
	response_left = maxf(0,response_left-dt)

func update_inset() -> void:
	if OS.get_name()=="Android":
		var safe := DisplayServer.get_display_safe_area()
		var screen := DisplayServer.screen_get_size()
		if safe.has_area() and screen.x>0:
			inset = Vector2(safe.position.max(screen-safe.end))*size/Vector2(screen)

func joy() -> Vector2:
	return Vector2(inset.x+149,size.y-inset.y-139)

func button(i: int) -> Vector2:
	return size-inset-BUTTON_OFFSETS[i]

func radius(i: int) -> float:
	return 67.0 if i==0 else (53.0 if i==4 else 47.0)

func tool(i: int) -> Rect2:
	var p := Vector2(size.x-inset.x-76,16+inset.y)
	return Rect2(p-[Vector2.ZERO,Vector2(126,0),Vector2(194,0),Vector2(262,0)][i],Vector2(116 if i==1 else 58,52))

func result_button(restart: bool) -> Rect2:
	return Rect2(size*0.5+Vector2(-258 if restart else 16,85),Vector2(242,63))

func _draw() -> void:
	if w.ended:
		if scene.finale>=1.85:
			result()
		return
	zones()
	units()
	minimap()
	resources()
	score()
	tools()
	joystick()
	for i in w.aim.specs.size():
		skill(i)
	cast_status()
	# Keep names legible when the aim thumb crosses an adjacent label.
	for i in range(1,w.aim.specs.size()):
		label(txt(w.aim.specs[i].code),button(i)+Vector2(0,radius(i)+17),15)
	if w.spawn_left>0 or w.respawn>0:
		countdown()

func map_point(p: Vector2) -> Vector2:
	return inset+Vector2(126,91)+p*MAP_SCALE

func minimap() -> void:
	var box := Rect2(inset+Vector2(14,13),Vector2(224,156))
	panel(box.grow(3),SHADOW,Color(EDGE,0.65),17,0)
	panel(box,Color("0b2733ea"),EDGE,14,0.04)
	var origin := map_point(Vector2.ZERO)
	draw_rect(Rect2(origin-Vector2(8,69),Vector2(16,138)),Color("1a526b"))
	for path in w.field.lanes:
		var line := PackedVector2Array()
		for point in path:
			line.append(map_point(point))
		draw_polyline(line,Color("99bbb86e"),8.5,true)
		draw_polyline(line,Color("a6cdd45c"),2,true)
	for rect in w.field.walls:
		draw_rect(Rect2(map_point(rect.position),rect.size*MAP_SCALE),Color("56927d"))
	for camp in w.camps:
		if camp.timer>0:
			draw_arc(map_point(camp.p),4,0,TAU,12,Color(GOLD,0.56),1.5,true)
	for u in w.units:
		if u.hp<=0 or u.kind=="hero" or not w.visible_enemy(u):
			continue
		var p := map_point(u.p)
		var c: Color = TEAM[u.team]
		if u.structure or u.kind=="guardian":
			var r := 7 if u.kind=="tower" else 10
			if u.kind=="guardian":
				c = PLUM
			diamond(p,r+2,INK,0.91)
			diamond(p,r,c,0.91)
			diamond(p,r-3,c.darkened(0.56),0.8)
			bar(p+Vector2(0,r+2),14,2,u.hp/u.max_hp,c)
		else:
			draw_circle(p,2.7 if u.minion else 5,SHADOW)
			draw_circle(p,2.1 if u.minion else 4,c)
	if w.hero.hp>0:
		var p := map_point(w.hero.p)
		var dir: Vector2 = w.heading
		draw_circle(p,9,INK)
		draw_circle(p,7,GREEN)
		draw_colored_polygon([p+dir*12,p-dir*4+dir.orthogonal()*4,p-dir*4-dir.orthogonal()*4],WHITE)
	for s in [-1,1]:
		diamond(origin+Vector2(112*s,0),7,GOLD)

func glyph(code: String,p: Vector2,r: float,tint := Color.WHITE) -> void:
	draw_texture_rect(GLYPHS[code],Rect2(p-Vector2.ONE*r,Vector2.ONE*r*2),false,tint)

func resources() -> void:
	var p := inset+Vector2(253,14)
	panel(Rect2(p,Vector2(269,83)),Color("070d1fe8"),EDGE,14)
	var medal := p+Vector2(35,41)
	draw_circle(medal,27,INK)
	draw_arc(medal,27,0,TAU,48,accent,1.5,true)
	aura(medal,26,Color(accent,0.6))
	glyph("A" if scene.jester else "tide",medal,22)
	label(txt(hero_name).to_upper(),p+Vector2(117,20),18,WHITE,true,true)
	label("%d HP"%ceili(w.hero.hp),p+Vector2(214,19),15,GREEN)
	var hp: float = w.hero.hp/w.hero.max_hp
	var danger := RED if hp<0.25 else GREEN
	bar(p+Vector2(161,41),178,13,hp,danger,6)
	bar(p+Vector2(128,63),112,8,w.mana/500,BLUE)
	label("%d MP"%int(w.mana),p+Vector2(221,62),14,BLUE)
	if hp<0.25 and hp>0:
		draw_rect(Rect2(Vector2.ZERO,size),Color(RED,0.27+0.17*sin(w.age*7)),false,14)
	if w.buff>0:
		ribbon("%s   +35%%   %ds"%[txt("relic"),ceili(w.buff)],inset+Vector2(126,201),GOLD,16)

func clock_text() -> String:
	return "%02d:%02d"%[int(w.age/60),int(w.age)%60]

func score() -> void:
	var narrow := size.x-2*inset.x<1215
	var x := size.x*0.5
	var p := Vector2(x+(91 if not narrow else 0),inset.y+(134 if narrow else 39))
	panel(Rect2(p-Vector2(181,25),Vector2(362,49)),Color("081226ea"),EDGE,16)
	for i in 2:
		var s := i*2-1
		var c: Color = TEAM[i]
		var crystal := p+Vector2(s*157,0)
		diamond(crystal,14,c)
		diamond(crystal,9,c.darkened(0.48))
		star(crystal,6,WHITE)
		bar(p+Vector2(s*96,0),86,9,w.cores[i].hp/w.cores[i].max_hp,c,3)
	label(clock_text(),p,22,GOLD)
	panel(Rect2(p+Vector2(-159,24),Vector2(318,33)),Color("070e20d7"),Color(EDGE,0.65),10,0.045)
	label("%s %d   %ds"%[txt("wave"),w.wave,ceili(w.wave_in)],p+Vector2(-69,40),15)
	diamond(p+Vector2(22,40),5,GOLD)
	var timer: String = "%ds"%ceili(w.objective.timer) if w.objective.timer>0 else txt("alive")
	label(txt("relic")+"  "+timer,p+Vector2(88,40),15,GOLD)
	var alert := ""
	if not w.threat.is_empty():
		alert = "tower"
	elif not w.danger.is_empty():
		alert = "danger"
	elif w.concealed and w.exposed<=0:
		alert = "brush"
	if alert:
		var at := Vector2(x,p.y+87)
		ribbon(txt(alert),at,GREEN if alert=="brush" else RED)
		if alert!="brush":
			label("!",at-Vector2(width(txt(alert),18)*0.5+46,0),26,RED)

func tools() -> void:
	for i in 4:
		var box := tool(i)
		var p := box.get_center()
		panel(box,Color("081326df"),EDGE,11)
		match i:
			0:
				menu_icon(p)
			1:
				label(txt("auto" if w.aim.auto_target else "manual"),p,18,GOLD)
			2,3:
				draw_line(p-Vector2(11,0),p+Vector2(11,0),GOLD,2.8,true)
				if i==3:
					draw_line(p-Vector2(0,11),p+Vector2(0,11),GOLD,2.8,true)

func joystick() -> void:
	var p := joy()
	var axis: Vector2 = scene.pad.axis()
	draw_circle(p,97,Color(INK,0.42))
	draw_arc(p,95,0,TAU,72,Color(accent,0.67),1.6,true)
	draw_arc(p,70,0,TAU,72,Color(WHITE,0.18),1.5,true)
	for i in 8:
		var a := i*TAU/8
		var dir := Vector2.from_angle(a)
		var center := p+dir*80
		var c := WHITE if i%2==0 else Color(accent,0.58)
		draw_arc(p,88,a-0.28,a+0.28,14,Color(accent,0.69),3.2,true)
		draw_polyline([center-dir*6+dir.orthogonal()*7,center,center-dir*6-dir.orthogonal()*7],c,2,true)
	if axis.length()>0:
		draw_arc(p,94,axis.angle()-0.47,axis.angle()+0.47,18,GOLD,4,true)
	var thumb := p+axis*58
	draw_circle(thumb,38,Color(INK,0.75))
	aura(thumb,38,Color(accent,0.67))
	for rad in [29,36]:
		draw_arc(thumb,rad,0,TAU,48,accent if rad==36 else Color(accent,0.38),1.7,true)
	diamond(thumb,13,accent)
	diamond(thumb,8,INK)
	star(thumb,5,WHITE)

func skill(i: int) -> void:
	var b := button(i)
	var r := radius(i)
	var spec: Dictionary = w.aim.specs[i]
	var code: String = "tide" if i==0 and not scene.jester else spec.code
	var cd: float = w.aim.remaining[i]
	var held: bool = scene.pad.basic_held if i==0 else w.aim.slot==i
	var blocked: bool = w.mana<spec.cost
	var rim := GOLD if i==0 or i==4 else accent
	var ink: Color = INKS[code]
	if cd>0 or blocked:
		rim = STEEL
		ink = Color("3a5279")
	elif held:
		rim = WHITE
		r += 3
	draw_circle(b,r+6,Color("090c21eb"))
	draw_circle(b,r,Color(ink.darkened(0.55),0.95))
	aura(b+Vector2.DOWN*r*0.12,r*0.93,ink)
	draw_arc(b,r+3,0,TAU,64,Color(rim,0.6),1.5,true)
	draw_arc(b,r,0,TAU,64,rim.darkened(0.32),3.0,true)
	draw_arc(b,r,-PI*0.93,-PI*0.07,32,rim,2.6,true)
	draw_arc(b,r-5,PI*0.12,PI*0.88,32,Color(rim,0.49),1,true)
	var a := b-Vector2(0,7 if i==0 else 0)
	glyph(code,a,r*0.75,Color.WHITE if cd<=0 and not blocked else Color("8496ad"))
	if cd>0:
		draw_circle(b,r-3,Color("060c20ba"))
		draw_arc(b,r-3,-PI/2,TAU*cd/spec.cd-PI/2,54,WHITE,4,true)
		label("%.1f"%cd if cd<10 else str(ceili(cd)),b,27)
	elif blocked:
		label("%d MP"%spec.cost,b,17,BLUE)
	if i>0:
		var key := b+Vector2(-r*0.74,r*0.65)
		diamond(key,18,rim,1.0)
		diamond(key,16,INK,1.0)
		label(w.aim.LABELS[i],key,15,GOLD)
	elif cd<=0:
		label(txt("attack") if OS.has_feature("mobile") else "Space",b+Vector2(0,39),16,GOLD)
	if cd>0 and cd>spec.cd-0.3:
		var t: float = (spec.cd-cd)/0.3
		draw_arc(b,r+22*t,0,TAU,56,Color(GOLD,1-t),3,true)

func countdown() -> void:
	var spawning: bool = w.spawn_left>0
	var title := txt(hero_name).to_upper() if spawning else txt("respawn")
	var time: float = w.spawn_left if spawning else w.respawn
	var p := Vector2(size.x*0.5,size.y*0.5-(164 if spawning else 92))
	wings(p,106,59,accent)
	label(title,p,28,WHITE,true,true)
	label("%.1f"%time,p+Vector2(0,32),23,GOLD)

func result() -> void:
	var p := size*0.5
	var c := GOLD if w.won else RED
	draw_rect(Rect2(Vector2.ZERO,size),Color("020617ab"))
	var r := Rect2(p-Vector2(338,197),Vector2(676,394))
	panel(r.grow(6),SHADOW,c,45)
	panel(r,Color("070f23eb"),c,40,0.08,2)
	panel(r.grow(-10),Color("05081b75"),Color(c,0.39),32)
	var crest := p-Vector2(0,178)
	draw_circle(crest,63,INK)
	aura(crest,62,Color(c,0.57))
	for rad in [58,63]:
		draw_arc(crest,rad,0,TAU,72,c,1.6,true)
	glyph("Q" if w.won else ("A" if scene.jester else "tide"),crest,42)
	wings(crest,74,164,c)
	label("N E X U S    S A G A",p-Vector2(0,88),16,c,true,true)
	label(txt("won" if w.won else "lost").to_upper(),p-Vector2(0,31),51,c,true,true)
	label("%s    ·    %s    ·    %s %d"%[txt(hero_name),clock_text(),txt("wave"),w.wave],p+Vector2(0,32),20)
	for replay in [true,false]:
		var box := result_button(replay)
		if replay:
			cta(box,txt("replay"))
		else:
			panel(box,INK,GOLD,14)
			label(txt("menu"),box.get_center(),21,GOLD)
	for side in [-1,1]:
		for i in 10:
			var t := fmod(i*53.0+scene.finale*42,370.0)
			var at := p+Vector2(side*(364+83*absf(sin(i*7.0+t*0.003))),194-t)
			star(at,5+5*absf(sin(i*5.2)),Color(c,sin(PI*t/370)))

extends "res://roster/marisa/aim.gd"

# Suppress partial world labels beyond the cutout or under a skill button.
var world_labels := false

func readable(pt: Vector2) -> bool:
	if not Rect2(58,110,size.x-116,size.y-130).has_point(pt):
		return false
	for i in CODES.size():
		if pt.distance_to(button(i)) < radius(i)+35:
			return false
	return true

func caption(text: String, pos: Vector2, px: int, color: Color, outline := 0) -> void:
	if not world_labels or readable(pos):
		super(text,pos,px,color,outline)

func bar(center: Vector2, w: float, h: float, fraction: float, tint: Color) -> void:
	if not world_labels or readable(center):
		super(center,w,h,fraction,tint)

func _draw() -> void:
	if arena.camera == null:
		return
	world_labels = true
	zone_cards()
	if game.hp > 0:
		draw_targeting()
		if arena.view != 2 or dragging():
			var top := project(game.pos,hero.position.y+2.52)-Vector2(0,20)
			bar(top,104,7,game.hp/float(game.LIFE),AQUA)
			bar(top+Vector2(0,8),104,4,game.mana/float(game.MANA),LILAC)
			caption("Marisa",top-Vector2(0,18),16,PAPER,5)
	projectiles()
	statuses()
	world_labels = false
	draw_header()
	draw_movement()
	draw_actions()
	draw_vitals()
	if arena.host.winner != -1:
		panel(Rect2(size/2 - Vector2(170,62),Vector2(340,124)),INK,GOLD)
		caption("Menang" if arena.host.winner == Fighter.Team.AZURE else "Kalah",size/2-Vector2(0,22),32,GOLD)
		caption("Ketik untuk main semula",size/2+Vector2(0,24),17,PAPER)

func draw_header() -> void:
	panel(Rect2(22,14,239,62),INK,GOLD,10)
	mask(Vector2(56,45),22,GOLD)
	caption("NEXUS SAGA",Vector2(163,34),19,GOLD)
	caption("Marisa   /   Arena latihan",Vector2(163,56),14,PAPER)
	for i in 3:
		var on: bool = i == arena.view
		panel(tab(i),AQUA if on else INK,AQUA if on else GOLD)
		caption(["1   MOBA","2   ¾","3   Dekat"][i],tab(i).get_center(),16,INK if on else PAPER)
	for i in 2:
		panel(utility(i),INK,GOLD)
		caption(["T   + Musuh","G   Reset"][i],utility(i).get_center(),15,PAPER)
	var host = arena.host
	var mid := Vector2(size.x/2,83)
	panel(Rect2(mid-Vector2(160,16),Vector2(320,32)),INK,GOLD)
	for unit in [host.home,host.enemy_base]:
		var ally: bool = unit == host.home
		bar(mid+Vector2(-94 if ally else 94,0),108,8,float(unit.health)/unit.max_health,AQUA if ally else RED)
	var seconds := int(host.clock)
	caption("%02d:%02d" % [seconds/60,seconds%60],mid,16,GOLD)
	if arena.debug:
		panel(Rect2(22,87,292,260),INK,LILAC)
		caption("LOG   /   %.2f s" % (game.tick/60.0),Vector2(168,111),14,GOLD)
		for i in mini(9,game.logbook.size()):
			caption(game.logbook[i],Vector2(168,139+i*23),13,AQUA if i==0 else PAPER)

func draw_movement() -> void:
	var p := pivot()
	draw_circle(p,102,Color("11183478"),true,-1,true)
	draw_circle(p,102,Color("efffffc9"),false,2,true)
	draw_circle(p,75,Color("deffff65"),false,1.5,true)
	for i in 8:
		var d := Vector2.RIGHT.rotated(PI*i/4)
		var tip := p+d*95
		var side := d.orthogonal()*6
		draw_colored_polygon([tip,tip-d*10+side,tip-d*10-side],AQUA if hero.stick.dot(d)>0.7 else PAPER)
	var grip: Vector2 = p+hero.stick*81
	draw_circle(grip,41,INK,true,-1,true)
	draw_circle(grip,40,AQUA,false,2.5,true)
	star(grip,19,AQUA,PI/4)
	star(grip,13,LILAC)

func draw_actions() -> void:
	for i in CODES.size():
		var code: String = CODES[i]
		var pt := button(i)
		var r := radius(i)
		var active := skill == code
		var tint := (GOLD if i >= 3 else LILAC) if not active else (RED if canceling else AQUA)
		var spec: Dictionary = game.SKILLS[code]
		var left: int = game.cooldown(code)
		draw_circle(pt+Vector2(0,4),r+6,Color("120b2a66"),true,-1,true)
		draw_circle(pt,r+4,INK,true,-1,true)
		draw_circle(pt,r,Color("25214a") if i==4 else Color("35185e"),true,-1,true)
		glow(pt,r,Color(tint,0.5) if active else VIOLET)
		draw_circle(pt,r,tint,false,4 if active else 2.5,true)
		draw_circle(pt,r-6,Color(tint,0.5),false,1.5,true)
		if i == 4:
			card(pt+Vector2(-16,2),28,-0.42,GOLD)
			card(pt+Vector2(12,-5),32,0.28,PAPER)
			star(pt+Vector2(38,-30),11,MAGENTA)
		else:
			glyph(code,pt)
		if left>0 or game.mana<spec.cost or game.hp<=0:
			draw_circle(pt,r-1,Color("120921dc"))
			if left>0:
				draw_arc(pt,r,-PI/2,TAU*float(left)/spec.cd-PI/2,64,AQUA,4,true)
				caption("%.1f" % (left/60.0),pt,24,PAPER,3)
			else:
				caption("MP" if game.hp>0 else "—",pt,18,LILAC)
		var title := "%s  %s" % [CAPS[i] if i != 4 else "",LABELS[i]]
		var label_pos := pt+Vector2(0,r-1)
		var w := 56 if i in [1,2] else 44
		panel(Rect2(label_pos-Vector2(w,13),Vector2(w*2,26)),INK,tint,6)
		caption(title.strip_edges(),label_pos,15,tint)
		if spec.cost > 0:
			caption("%d MP" % spec.cost,pt-Vector2(0,r-5),14,AQUA if game.mana>=spec.cost else RED,5)
	if aiming():
		var stop := cancel_pos()
		draw_circle(stop,52,RED if canceling else Color("431632db"),true,-1,true)
		draw_circle(stop,52,PAPER if canceling else RED,false,3,true)
		for side in [-1,1]:
			var d := Vector2(12,12*side)
			draw_line(stop-Vector2(0,10)-d,stop-Vector2(0,10)+d,PAPER,4,true)
		caption("Batal",stop+Vector2(0,21),16,PAPER)
		if dragging():
			var knob := origin+travel.limit_length(THROW)
			draw_line(origin,knob,Color(PAPER,0.68),3,true)
			draw_circle(knob,22,Color(INK,0.6))
			draw_circle(knob,22,RED if canceling else AQUA,false,3,true)

func draw_vitals() -> void:
	var mid := vitals()-Vector2(62,0)
	panel(Rect2(mid-Vector2(158,41),Vector2(316,82)),INK,GOLD,10)
	for i in 2:
		var at := mid+Vector2(0,-15+i*30)
		var tint := AQUA if i==0 else LILAC
		var v: int = game.hp if i==0 else game.mana
		var cap: int = game.LIFE if i==0 else game.MANA
		caption("HP" if i==0 else "MP",at-Vector2(128,0),15,tint)
		bar(at-Vector2(33,0),145,11,float(v)/cap,tint)
		caption("%d / %d" % [v,cap],at+Vector2(96,0),15,PAPER)
	var lock := target_button()
	var color := GOLD if arena.pinned else AQUA
	panel(lock,INK,color)
	var name_tag: String = arena.locked.get("title","Musuh") if not arena.locked.is_empty() else "Tanah"
	caption(name_tag if arena.pinned else "AUTO",lock.get_center()-Vector2(0,15),15,PAPER)
	caption("Lepaskan" if arena.pinned else "Kunci",lock.get_center()+Vector2(0,12),17,color)
	var tip := ""
	if game.hp == 0:
		tip = "Menunggu untuk hidup semula"
	elif aiming():
		tip = "Lepas untuk batal" if canceling else "%s   •   %.1f unit" % [game.SKILLS[skill].name,game.pos.distance_to(destination())]
	elif note_time > 0:
		tip = note
	elif game.tick < 360 and arena.view != 2 and not arena.pinned:
		tip = "Ketik musuh untuk kunci   •   Seret ikon untuk bidik"
	if not tip.is_empty():
		caption(tip,vitals()-Vector2(0,65),16,PAPER,6)

func circle_on_floor(at: Vector2, r: float, color: Color, fill: bool) -> void:
	var edge := PackedVector2Array()
	for i in 80:
		edge.append(project(at+Vector2.from_angle(TAU*i/80)*r))
	if fill:
		draw_colored_polygon(edge,Color(color,0.14))
	edge.append(edge[0])
	draw_polyline(edge,Color(INK,0.42),5,true)
	draw_polyline(edge,color,2.5,true)

func draw_targeting() -> void:
	var goal: Vector2 = arena.goal()
	var dest: Vector2 = destination() if aiming() else goal
	var tint := GOLD if arena.pinned else RED
	if aiming():
		tint = RED if canceling else AQUA
		var spec: Dictionary = game.SKILLS[skill]
		circle_on_floor(game.pos,spec.reach,Color(tint,0.58),false)
		circle_on_floor(game.pos if skill=="F" else dest,spec.size,tint,true)
		var start := project(game.pos)
		var end := project(dest)
		var dir := start.direction_to(end)
		if start.distance_to(end) > 36:
			draw_dashed_line(start,end,INK,5,12,true,true)
			draw_dashed_line(start,end,tint,2.5,12,true,true)
			if skill == "F":
				draw_colored_polygon([end,end-dir*26+dir.orthogonal()*12,end-dir*26-dir.orthogonal()*12],tint)
	elif skill == "A":
		circle_on_floor(game.pos,game.SKILLS.A.reach,Color(GOLD,0.72),false)
	var at := project(dest)
	for i in 4:
		var a := PI*0.5*i
		draw_arc(at,30,a-0.35,a+0.35,12,INK,5,true)
		draw_arc(at,30,a-0.35,a+0.35,12,tint,3,true)
		star(at+Vector2.RIGHT.rotated(a)*35,5,tint,a)
	if arena.pinned or aiming():
		draw_circle(at,4,tint)

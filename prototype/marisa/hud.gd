extends "res://prototype/marisa/effects.gd"
const CODES := ["Q","E","F","R","A"]
const CAPS := ["Q","E","SHIFT","R","SPACE"]
const LABELS := ["Trap","Dynamite","Feint","Horn","Serang"]
var pointer := -2

func pivot() -> Vector2:
	return Vector2(108,size.y-110)

func tab(i: int) -> Rect2:
	return Rect2(size.x/2-148+99*i,19,96,35)

func button(i: int) -> Vector2:
	return Vector2(size.x-494+102*i,size.y-91 if i!=4 else size.y-103)

func panel(r: Rect2, fill: Color, edge: Color, n := 7.0) -> void:
	var a := r.position
	var b := r.end
	var p := PackedVector2Array([a+Vector2(n,0), Vector2(b.x-n,a.y), Vector2(b.x,a.y+n),
		b-Vector2(0,n), b-Vector2(n,0), Vector2(a.x+n,b.y), Vector2(a.x,b.y-n), a+Vector2(0,n)])
	draw_colored_polygon(p,fill)
	p.append(p[0])
	draw_polyline(p,edge,1.4,true)

func _process(_delta: float) -> void:
	queue_redraw()

func glyph(code: String, p: Vector2) -> void:
	match code:
		"A":
			card(p+Vector2(-11,1),19,-0.42,GOLD)
			card(p+Vector2(8,-3),22,0.28,PAPER)
			star(p+Vector2(25,-19),8,MAGENTA)
		"Q":
			draw_arc(p+Vector2(0,7),19,0,PI,24,MAGENTA,3,true)
			for i in range(-1,2):
				var v := p+Vector2(i*13,-15+7*absi(i))
				draw_colored_polygon(PackedVector2Array([v,v+Vector2(-5-i*4,23),v+Vector2(5-i*4,23)]),LILAC)
				star(v,6,GOLD)
			star(p+Vector2(0,7),8,MAGENTA)
		"E":
			star(p+Vector2(8,-3),24,GOLD,0.3)
			star(p+Vector2(8,-3),20,MAGENTA,1)
			card(p+Vector2(-6,1),17,-0.4,PAPER)
		"F":
			mask(p+Vector2(-6,-7),14,MAGENTA)
			mask(p+Vector2(6,6),15,PAPER)
		"R":
			horn(p,24,-0.54)
			star(p+Vector2(21,-19),6,PAPER)

func _draw() -> void:
	if arena.camera==null:
		return
	zone_cards()
	projectiles()
	if game.hp>0:
		var top := project(game.pos,hero.position.y+2.52)-Vector2(0,20)
		if arena.view!=2:
			bar(top,104,7,game.hp/float(game.LIFE),AQUA)
			bar(top+Vector2(0,8),104,4,game.mana/float(game.MANA),LILAC)
			caption("Marisa",top-Vector2(0,18),16,PAPER,5)
		if arena.pinned or game.pending.is_empty():
			var aim := project(arena.goal())
			var c := GOLD if arena.pinned else RED
			for i in 4:
				var a := PI*0.5*i
				draw_arc(aim,30,a-0.31,a+0.31,12,c,2.3,true)
				star(aim+Vector2.RIGHT.rotated(a)*34,4.5,c,a)
			if arena.pinned:
				draw_circle(aim,3,GOLD)
	statuses()
	panel(Rect2(22,18,235,56),INK,GOLD,10)
	mask(Vector2(56,46),21,GOLD)
	caption("NEXUS SAGA",Vector2(161,36),18,GOLD)
	caption("Marisa   /   Arena latihan",Vector2(161,57),13,PAPER)
	for i in 3:
		var on: bool = i==arena.view
		panel(tab(i),AQUA if on else INK,AQUA if on else GOLD)
		caption(["1   MOBA","2   ¾","3   Dekat"][i],tab(i).get_center(),14,INK if on else PAPER)
	for i in 2:
		var r := Rect2(size.x-275+130*i,19,122,35)
		panel(r,INK,GOLD)
		caption(["T   + Musuh","G   Reset"][i],r.get_center(),14,PAPER)
	var p := pivot()
	draw_circle(p,68,Color("14163294"),true,-1,true)
	draw_circle(p,68,Color("ffdf9dc9"),false,2,true)
	for i in 8:
		var d := Vector2.RIGHT.rotated(PI*i/4.0)
		var tip := p + d*59
		var side := d.orthogonal()*4
		draw_colored_polygon(PackedVector2Array([tip,tip-d*7+side,tip-d*7-side]),PAPER)
	var grip: Vector2 = p + hero.stick * 46
	draw_circle(grip,28,INK,true,-1,true)
	draw_circle(grip,26,AQUA,false,2,true)
	caption("WASD",grip,12,PAPER)
	caption("L   Log   •   P   Ronda",p+Vector2(0,85),13,PAPER,4)
	var center := Vector2(size.x*0.36,size.y-71)
	panel(Rect2(center-Vector2(190,48),Vector2(380,96)),INK,GOLD,11)
	caption("MARISA",center+Vector2(-134,-26),15,GOLD)
	caption("HP",center+Vector2(-153,0),13,AQUA)
	caption("MP",center+Vector2(-153,23),13,LILAC)
	var status: String = "Klik tanah untuk membidik" if not arena.pinned else "Esc untuk sasaran auto"
	if game.hp==0:
		status="G   Pulih Marisa"
	elif game.pursuit:
		status="Musuh meronda"
	caption(status,center+Vector2(54,-26),13,PAPER)
	bar(center+Vector2(-20,0),211,10,game.hp/float(game.LIFE),AQUA)
	bar(center+Vector2(-20,23),211,10,game.mana/float(game.MANA),LILAC)
	caption("%d / %d" % [game.hp,game.LIFE],center+Vector2(136,0),13,PAPER)
	caption("%d / %d" % [game.mana,game.MANA],center+Vector2(136,23),13,PAPER)
	for i in CODES.size():
		var code: String = CODES[i]
		var pt := button(i)
		var radius := 48.0 if i==4 else 38.0
		var accent := GOLD if i>=3 else LILAC
		var spec: Dictionary = game.SKILLS[code]
		var left := int(game.cooldown(code))
		draw_circle(pt,radius+4,INK,true,-1,true)
		draw_circle(pt,radius,Color("34145e"),true,-1,true)
		glow(pt,radius,VIOLET)
		draw_circle(pt,radius,accent,false,2.3,true)
		draw_circle(pt,radius-5,Color("b087db86"),false,1.1,true)
		glyph(code,pt)
		if left>0 or game.mana<spec.cost or game.hp<=0:
			draw_circle(pt,radius-1,Color("120921d9"))
			if left>0:
				draw_arc(pt,radius,-PI/2,TAU*(1.0-float(left)/spec.cd)-PI/2,56,AQUA,3,true)
				caption("%.1f" % (left/60.0),pt,20,PAPER,3)
			else:
				caption("MP" if game.hp>0 else "—",pt,16,LILAC)
		var hotkey := pt-Vector2(0,radius+4)
		panel(Rect2(hotkey-Vector2(26,11),Vector2(52,22)),INK,accent,4)
		caption(CAPS[i],hotkey,12,accent)
		caption(LABELS[i],Vector2(pt.x,size.y-32),15,PAPER,4)
	if arena.debug:
		panel(Rect2(22,87,292,260),INK,LILAC)
		caption("LOG   /   %.2f s" % (game.tick/60.0),Vector2(168,111),14,GOLD)
		for i in mini(9,game.logbook.size()):
			caption(game.logbook[i],Vector2(168,139+i*23),13,AQUA if i==0 else PAPER)
	elif not game.logbook.is_empty():
		panel(Rect2(22,82,235,29),Color("19132fcf"),Color("dfb5ff77"),5)
		caption(game.logbook.front(),Vector2(140,96),12,PAPER)

func press(pos: Vector2, id: int, down: bool) -> void:
	if not down:
		if id==pointer:
			pointer=-2
			hero.stick=Vector2.ZERO
		return
	if pos.distance_to(pivot())<78 and pointer==-2:
		pointer=id
		drag(pos,id)
		return
	for i in 3:
		if tab(i).has_point(pos):
			arena.set_view(i)
			return
	for i in 2:
		if Rect2(size.x-275+130*i,19,122,35).has_point(pos):
			arena.command(["T","G"][i])
			return
	for i in CODES.size():
		if pos.distance_to(button(i))<53:
			arena.command(CODES[i])
			return
	if pos.x<257 and pos.y<114:
		arena.debug=not arena.debug
	else:
		arena.select_ground(pos)

func drag(pos: Vector2, id: int) -> void:
	if pointer==id:
		hero.stick=((pos-pivot())/61.0).limit_length()

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		press(event.position,event.index,event.pressed)
	elif event is InputEventScreenDrag:
		drag(event.position,event.index)
	elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		press(event.position,-1,event.pressed)
	elif event is InputEventMouseMotion:
		drag(event.position,-1)

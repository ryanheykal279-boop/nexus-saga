extends Control
## Project transient effects from the arena plane. Runes are rendered in 3D below the actors.
const INK := Color("19132ff2")
const GOLD := Color("ffd484")
const AQUA := Color("59ffe1")
const MAGENTA := Color("ff49ce")
const VIOLET := Color("8531ef")
const LILAC := Color("dfb5ff")
const PAPER := Color("fff5e1")
const DARK := Color("381059")
const RED := Color("ff6179")
@onready var arena = get_parent()
@onready var hero = arena.get_node("Hero")
@onready var game = arena.game
var font := ThemeDB.fallback_font

func caption(text: String, pos: Vector2, px: int, color: Color, outline := 0) -> void:
	var start := (pos - Vector2(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x * 0.5, -px * 0.34)).round()
	if outline:
		draw_string_outline(font,start,text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,outline,INK)
	draw_string(font,start,text,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func star(p: Vector2, r: float, tint: Color, angle := 0.0) -> void:
	var a := Vector2.UP.rotated(angle)*r
	var b := a.orthogonal()
	draw_colored_polygon(PackedVector2Array([p+a,p+(a+b)*0.18,p+b*0.78,p+(b-a)*0.18,p-a,p-(a+b)*0.18,p-b*0.78,p+(a-b)*0.18]),tint)

func glow(p: Vector2, r: float, color: Color) -> void:
	for i in 5:
		draw_circle(p,r*(1-i*0.165),Color(color,color.a*(0.055+0.044*i)),true,-1,true)

func mask(p: Vector2, r: float, tint: Color) -> void:
	draw_set_transform(p,0.0,Vector2.ONE*(r/16.0))
	var shape := PackedVector2Array([Vector2(-17,-11),Vector2(-7,-7),Vector2(0,-4),Vector2(7,-7),Vector2(17,-11),Vector2(14,3),Vector2(8,9),Vector2(0,13),Vector2(-8,9),Vector2(-14,3)])
	draw_colored_polygon(shape,tint)
	shape.append(shape[0])
	draw_polyline(shape,DARK,1.3,true)
	for s in [-1,1]:
		draw_colored_polygon(PackedVector2Array([Vector2(2*s,3),Vector2(6*s,-1),Vector2(12*s,-3),Vector2(9*s,3),Vector2(5*s,4)]),DARK)
	star(Vector2(0,-7),5.0,GOLD)
	draw_set_transform(Vector2.ZERO)

func card(p: Vector2, r: float, angle: float, color: Color) -> void:
	draw_set_transform(p,angle)
	var rect := Rect2(-r*0.69,-r,1.38*r,2*r)
	draw_rect(rect,DARK)
	draw_rect(rect,color,false,2,true)
	star(Vector2.ZERO,r*0.76,color)
	draw_circle(rect.position+Vector2.ONE*3,1.0,GOLD)
	draw_circle(rect.end-Vector2.ONE*3,1.0,GOLD)
	draw_set_transform(Vector2.ZERO)

func horn(p: Vector2, r: float, angle: float) -> void:
	draw_set_transform(p,angle,Vector2.ONE*r/20.0)
	draw_circle(Vector2(-11,1),7,DARK)
	draw_circle(Vector2(-11,1),6,MAGENTA)
	draw_circle(Vector2(-13,-1),2.2,PAPER)
	draw_arc(Vector2(2,4),7.0,-0.25,PI*1.2,18,GOLD,3.0,true)
	draw_colored_polygon(PackedVector2Array([Vector2(-7,3),Vector2(-7,-2),Vector2(6,-4),Vector2(17,-11),Vector2(17,10),Vector2(6,4)]),GOLD)
	draw_line(Vector2(-6,0),Vector2(16,-6),PAPER,2.0,true)
	draw_line(Vector2(17,-11),Vector2(17,10),PAPER,3.5,true)
	draw_set_transform(Vector2.ZERO)

func project(p: Vector2, elevation := 0.12) -> Vector2:
	return arena.camera.unproject_position(Vector3(p.x,elevation,p.y))

func bar(center: Vector2, w: float, h: float, fraction: float, tint: Color) -> void:
	var r := Rect2((center-Vector2(w,h)/2).round(),Vector2(w,h))
	draw_rect(r.grow(2),INK)
	draw_rect(r,Color("342846"))
	r.size.x*=clampf(fraction,0,1)
	draw_rect(r,tint)
	r.size.y=2.0
	draw_rect(r,Color(1,1,1,0.32))

func projectiles() -> void:
	var scale_fx := clampf(14.1/arena.camera.size,1,2.2)
	for e in game.fx:
		var t: float = float(game.tick-e.start)/(e.end-e.start)
		var p := project(e.p)
		var fade := clampf((1.0-t)*3.0,0.0,1.0)
		match e.kind:
			"horn":
				var start := project(e.p,1.86)
				var dir := (project(e.origin,1.86)-start).normalized()
				var a := dir.angle()
				var end := start+dir*35*scale_fx
				for j in 3:
					draw_arc(end,(23+fmod(t*50+j*8,25))*scale_fx,a-0.6,a+0.6,22,Color(GOLD,fade*0.84),2.0,true)
				glow(end,30*scale_fx,GOLD)
				horn(end,19*scale_fx,a)
			"card":
				var start := project(e.origin,1.32)
				var end := project(e.p,0.9)
				for i in (3 if e.text=="E" else 1):
					var loc := start.lerp(end,t)+Vector2((i-1)*31.0 if e.text=="E" else 0.0,-48.0-i*18)*sin(t*PI)*scale_fx
					var dir := (end-start).normalized()
					draw_line(loc-dir*34,loc,Color(MAGENTA,0.36),5.0,true)
					glow(loc,31*scale_fx,MAGENTA)
					card(loc,14*scale_fx,t*TAU+i*0.5,PAPER if i==1 else LILAC)
			"trail":
				var start := project(e.origin,0.83)
				var end := project(e.p,0.83)
				var dir := (end-start).normalized()
				for j in range(-4,5):
					var shift := dir.orthogonal()*j*4.0*scale_fx
					var a := start.lerp(end,t*0.44+0.015*j)+shift
					var b := start.lerp(end,minf(1,1.9*t)+0.015*j)+shift*0.25
					draw_line(a,b,Color(VIOLET,fade*0.4),9.0,true)
					draw_line(a,b,Color(LILAC if j%2 else MAGENTA,fade),1.7,true)
					star(a,7.0,Color(PAPER,fade))
			"number","wound":
				p=project(e.p,2.83)+Vector2(0,-96-t*68)
				caption(e.text,p,23,Color(RED if e.kind=="wound" else GOLD,fade),4)
			"mask","glint":
				var loc := project(e.p,2.35)
				for j in 5:
					star(loc+Vector2.RIGHT.rotated(j*TAU/5+t)*t*50,7*fade,GOLD)
			_:
				if e.kind=="trap" or e.kind=="plant":
					for j in 8:
						var dir := Vector2.RIGHT.rotated(TAU*j/8.0)
						var foot := project(e.p+dir*0.83)
						var tip := project(e.p+dir*1.16,0.24+sin(t*PI)*0.8)
						draw_colored_polygon(PackedVector2Array([foot-Vector2(6,0),tip,foot+Vector2(6,0)]),Color(MAGENTA,fade*0.74))
						star(tip,6.0*fade,GOLD)
				var count := 25 if e.kind=="R" else 14
				for j in count:
					var dir := Vector2.RIGHT.rotated(j*TAU/count+0.3)
					var spread: float = (0.35+0.63*absf(sin(j*2.8)))*e.radius
					var off := dir*spread*(0.17+0.83*sqrt(t))
					var y := 0.17+sin(t*PI)*((j%4)*0.32+0.65)
					var head := project(e.p+off,y)
					# Keep the flash outside faces and the caster silhouette.
					if head.distance_to(project(game.pos,1.48))<39*scale_fx:
						continue
					var over_face := false
					for j2 in mini(game.enemies.size(),arena.bots.size()):
						var face := project(game.enemies[j2].p,arena.bots[j2].position.y+1.23)
						if head.distance_to(face)<26*scale_fx:
							over_face=true
							break
					if over_face:
						continue
					var base := project(e.p+off*0.62,0.25+y*0.32)
					var col := Color(GOLD if j%4==0 else (MAGENTA if j%2 else LILAC),fade)
					draw_line(base,head,Color(VIOLET,0.36*fade),7.0,true)
					draw_line(base,head,col,2.0,true)
					glow(head,10*scale_fx,col)
					if j%5==0 and e.kind in ["E","R","F"]:
						card(head,9*scale_fx,j+t*PI,col)
					else:
						star(head,(6+j%5)*fade,col,t)

func statuses() -> void:
	var time: float = game.tick/60.0
	if arena.clone.visible:
		var echo := project(game.mirror.p,2.56)-Vector2(0,16)
		bar(echo,76,5,game.mirror.hp/300.0,LILAC)
		caption("Cermin  %.1f" % ((game.mirror.end-game.tick)/60.0),echo-Vector2(0,16),14,PAPER,4)
	var taken := [Rect2(project(game.pos,hero.position.y+2.52)-Vector2(56,54),Vector2(112,55))]
	if arena.clone.visible:
		taken.append(Rect2(project(game.mirror.p,2.56)-Vector2(43,43),Vector2(86,43)))
	for i in mini(game.enemies.size(),arena.bots.size()):
		var d: Dictionary = game.enemies[i]
		if not game.visible_enemy(d):
			continue
		var y: float = arena.bots[i].position.y
		var top := project(d.p,y+2.03)-Vector2(0,18 if game.active(d,"stun") else 10)
		var anchor := top
		var row := Rect2(top-Vector2(49,76),Vector2(98,86))
		for attempt in 10:
			if not taken.any(func(r):return r.intersects(row)):
				break
			top.y-=90
			row.position.y-=90
		taken.append(row)
		if anchor!=top:
			draw_line(anchor,top,Color("fff1b9b0"),1.5,true)
		var labels := PackedStringArray()
		if game.active(d,"stun"):
			labels.append("STUN")
			for k in 3:
				var a := time*6+k*TAU/3.0
				star(project(d.p,y+1.9)+Vector2(27*cos(a),7*sin(a)),7.0,GOLD,time)
		if game.active(d,"air"):
			labels.append("UDARA")
		if game.active(d,"root"):
			labels.append("ROOT")
			for k in 4:
				var pt := project(d.p,0.36+k*0.14)
				draw_arc(pt,22,0,TAU,28,GOLD,1.7,true)
		if game.slow(d)>0:
			labels.append("−%d%%" % roundi(game.slow(d)*100))
			for k in [-1,1]:
				var pt := project(d.p,0.67)+Vector2(k*25,7*sin(time*6.0))
				for j in 2:
					draw_polyline(PackedVector2Array([pt+Vector2(-6,-3),pt+Vector2(0,3),pt+Vector2(6,-3)]),AQUA,2,true)
					pt.y+=6
		if game.active(d,"sight"):
			labels.append("MATA")
		if game.in_zone(d):
			labels.append("AS↓")
		bar(top,88,7,float(d.hp)/d.get("capacity",game.HP),RED)
		caption("%s   %d" % [d.get("title","M%d" % d.id),d.hp],top-Vector2(0,15),14,PAPER,4)
		if d.marks>0:
			var tint: Color = [LILAC,MAGENTA,GOLD][d.marks-1]
			bar(top+Vector2(0,8),88,2,(d.until.mark-game.tick)/240.0,tint)
			for j in d.marks:
				var loc := top+Vector2((j-(d.marks-1)*0.5)*26,-39)
				glow(loc,20,MAGENTA)
				mask(loc,12,tint)
		if not labels.is_empty():
			var status := "  ".join(labels)
			if game.enemies.size()>1:
				status=labels[0] if not game.active(d,"air") else "STUN  ↑"
			caption(status,top-Vector2(0,63 if d.marks else 36),12,AQUA,4)

func zone_cards() -> void:
	var time: float = game.tick/60.0
	if not game.zone.is_empty():
		for i in 16:
			var angle := TAU*i/16.0+time*0.32
			var pos := project(game.zone.p+Vector2.RIGHT.rotated(angle)*5.3,0.42+0.28*sin(time*3+i))
			if pos.distance_to(project(game.pos,1.25))<54:
				continue
			if i%4==0:
				card(pos,11,0.36*sin(i+time),GOLD)
			else:
				star(pos,7.0,LILAC,time)

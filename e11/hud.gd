extends Control
## All circles on the playfield are projected from world-space radii.
const BLUE = Color("5cddff")
const RED = Color("ff6c79")
const GOLD = Color("ffda8e")
const GREEN = Color("65f0c7")
const INK = Color("0d192dee")
const WHITE = Color("f9f5e9")
const PLUM = Color("f08eff")
const TEAM = [BLUE,RED,GOLD]
const TAU_STEPS = 42
var scene
var w
var font := ThemeDB.fallback_font
var inset := Vector2.ZERO
var accent := BLUE

func _ready() -> void:
	w = scene.sim
	accent = PLUM if scene.jester else BLUE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(update_inset)
	update_inset()

func update_inset() -> void:
	if OS.get_name()=="Android":
		var safe := DisplayServer.get_display_safe_area()
		var screen := DisplayServer.screen_get_size()
		if safe.has_area() and screen.x>0:
			inset = Vector2(safe.position.max(screen-safe.end))*size/Vector2(screen)

func project(p: Vector2, h := 0.1) -> Vector2:
	return scene.camera.unproject_position(Vector3(p.x,h,p.y))

func joy() -> Vector2:
	return Vector2(inset.x+148,size.y-inset.y-137)

func button(i: int) -> Vector2:
	var offsets := [Vector2(126,113),Vector2(314,105),Vector2(309,225),Vector2(214,300),Vector2(105,370)]
	return size-inset-offsets[i]

func radius(i: int) -> float:
	return 63.0 if i==0 else (48.0 if i==4 else 43.0)

func tool(i: int) -> Rect2:
	var p := Vector2(size.x-inset.x-76,16+inset.y)
	return Rect2(p-[Vector2.ZERO,Vector2(126,0),Vector2(194,0),Vector2(262,0)][i],Vector2(116 if i==1 else 58,52))

func result_button(restart: bool) -> Rect2:
	return Rect2(size*0.5+Vector2(-236 if restart else 12,66),Vector2(224,62))

func label(s: String,p: Vector2,px := 17,c := WHITE,shadow := true) -> void:
	var at := (p+Vector2(-font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x/2,px*0.34)).round()
	if shadow:
		draw_string_outline(font,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,4,Color("0b1529c0"))
	draw_string(font,at,s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,c)

func panel(r: Rect2, fill := INK, edge := Color("7292ab"),cut := 9.0) -> void:
	var a := r.position
	var b := r.end
	var pts := PackedVector2Array([a+Vector2(cut,0),Vector2(b.x-cut,a.y),Vector2(b.x,a.y+cut),
		b-Vector2(0,cut),b-Vector2(cut,0),Vector2(a.x+cut,b.y),Vector2(a.x,b.y-cut),a+Vector2(0,cut)])
	draw_colored_polygon(pts,fill)
	pts.append(pts[0])
	draw_polyline(pts,edge,1.6,true)

func bar(p: Vector2,width: float,h: float,amount: float,color: Color) -> void:
	var a := p-Vector2(width,h)*0.5
	draw_rect(Rect2(a-Vector2(2,2),Vector2(width+4,h+4)),INK)
	draw_rect(Rect2(a,Vector2(width*clampf(amount,0,1),h)),color)

func ring(pos: Vector2,r: float,c: Color,fill := 0.0,thick := 2.0) -> void:
	var center := project(pos)
	var x := project(pos+Vector2.RIGHT*r)-center
	var y := project(pos+Vector2.DOWN*r)-center
	if not Rect2(Vector2.ZERO,size).grow(x.length()+3).has_point(center):
		return
	var path := PackedVector2Array()
	for i in TAU_STEPS:
		var t := TAU*i/TAU_STEPS
		path.append(center+cos(t)*x+sin(t)*y)
	if fill>0:
		draw_colored_polygon(path,Color(c,fill))
	path.append(path[0])
	draw_polyline(path,c,thick,true)

func diamond(p: Vector2,r: float,c: Color) -> void:
	draw_colored_polygon(PackedVector2Array([p+Vector2.UP*r,p+Vector2.RIGHT*r*0.74,
		p+Vector2.DOWN*r,p+Vector2.LEFT*r*0.74]),c)

func _draw() -> void:
	if w.ended:
		final_panel()
		return
	field_overlay()
	units()
	status()
	controls()
	if w.aim.slot>=0:
		preview()
	if w.spawn_left>0:
		spawn()
	elif w.respawn>0:
		label("Kembali dalam %.1f" % w.respawn,size*0.5,32,GOLD)

func field_overlay() -> void:
	if w.hero.hp>0:
		ring(w.hero.p,0.86,Color(accent,0.7),0.08)
	for tower in w.towers:
		if tower.hp>0 and tower.team==1 and tower.p.distance_to(w.hero.p)<14:
			var hot: bool = tower.p.distance_to(w.hero.p)<=tower.reach
			ring(tower.p,tower.reach,RED if hot else Color(RED,0.54),0.055)
	for camp in w.camps:
		if camp.timer>0 and camp.timer<=3:
			ring(camp.p,2.2+0.2*sin(8*w.age),GOLD,0.15)
			label("!  %.1f"%camp.timer,project(camp.p),19,GOLD)
		elif camp.wind>0 and not camp.mob.is_empty():
			ring(camp.mob.p,camp.mob.reach,RED,0.25)
			ring(camp.mob.p,camp.mob.reach*maxf(0.02,1-camp.wind/0.62),GOLD)
	for t in w.arsenal.traps:
		ring(t.p,t.radius,accent,0.16)
		diamond(project(t.p),11,GOLD)
	for z in w.arsenal.zones:
		ring(z.p,z.radius,GOLD if z.delay>0 else PLUM,0.12)
		for i in 9:
			diamond(project(z.p+Vector2.from_angle(i*TAU/9+w.age)*z.radius),9,GOLD)
	if not w.arsenal.echo.is_empty():
		var pos: Vector2 = w.arsenal.echo.p
		ring(pos,1.0,PLUM,0.2)
		diamond(project(pos,1),25,PLUM)
	for s in w.arsenal.shots:
		var a := project(s.p,0.76)
		draw_line(a,project(s.p+s.goal.direction_to(s.p)*1.55,0.76),Color(accent,0.75),5,true)
		draw_circle(a,11,Color(accent,0.38))
		diamond(a,10,GOLD if s.code=="E" else WHITE)
	for e in w.fx:
		var life: float = e.time/0.36
		if e.kind in ["beam","bolt","turret"]:
			var tint := RED if e.kind!="bolt" else BLUE
			var a := project(e.source,2.8 if e.kind=="turret" else 1.0)
			var b := project(e.p,0.72)
			draw_line(a,b,Color(tint,life*0.45),7,true)
			draw_line(a,b,Color(WHITE,life),2,true)
		else:
			var c := GOLD if e.kind=="break" else (RED if e.kind=="claw" else accent)
			ring(e.p,maxf(0.1,e.r*(1.1-life)),Color(c,life),life*0.13,3.0)
			for i in 7:
				diamond(project(e.p+Vector2.from_angle(TAU*i/7)*e.r*(1-life),life),6*life,c)

func units() -> void:
	var bounds := Rect2(Vector2.ZERO,size)
	var lock: Dictionary = w.aim.target if w.aim.slot>=0 else w.locked
	for u in w.units:
		if u.hp<=0:
			continue
		var h: float = 3.8 if u.structure else (3.1 if u.kind=="hero" else (u.radius*3.7 if u.team==2 else 1.55))
		var p := project(u.p,h)
		if not bounds.has_point(p):
			continue
		var color: Color = TEAM[u.team]
		if lock.get("id")==u.id:
			ring(u.p,u.radius+0.5,GOLD,0.05,3)
			diamond(p-Vector2(0,19),9,GOLD)
		if u.kind=="hero":
			bar(p,103,9,u.hp/u.max_hp,GREEN)
			bar(p+Vector2(0,10),103,4,w.mana/500,BLUE)
		else:
			bar(p,94 if u.structure else (53 if u.team==2 else 29),7 if u.structure else 4,u.hp/u.max_hp,color)
			for k in u.marks:
				diamond(p+Vector2(7*k-7,9),4,PLUM)
			if u.kind=="guardian":
				label("PENJAGA RELIK",p-Vector2(0,20),15,GOLD)
			elif u.stun>0:
				label("✦",p-Vector2(0,16),18,GOLD)

func map_point(p: Vector2) -> Vector2:
	return inset+Vector2(129,93)+p*2.48

func minimap() -> void:
	panel(Rect2(inset+Vector2(12,12),Vector2(234,163)),Color("0e2333ed"))
	draw_line(map_point(Vector2(0,-28)),map_point(Vector2(0,28)),Color("296678"),13)
	for path in w.field.lanes:
		for i in range(1,path.size()):
			draw_line(map_point(path[i-1]),map_point(path[i]),Color("66808c"),6,true)
	for rect in w.field.walls:
		draw_rect(Rect2(map_point(rect.position),rect.size*2.48),Color("496651"))
	for u in w.units:
		if u.hp<=0 or u.kind=="hero":
			continue
		var p := map_point(u.p)
		var c: Color = TEAM[u.team]
		if u.structure:
			diamond(p,10 if u.kind=="base" else 7,c)
		else:
			draw_circle(p,2 if u.minion else 4,c)
		if u.kind=="guardian":
			diamond(p,8,PLUM)
	var h := map_point(w.hero.p)
	draw_circle(h,8,INK)
	draw_circle(h,6,GREEN)
	draw_line(h,h+w.heading*12,WHITE,2.5)

func status() -> void:
	minimap()
	var left := inset+Vector2(265,17)
	panel(Rect2(left,Vector2(276,74)),INK,accent)
	label("MARISA" if scene.jester else "HANA",left+Vector2(57,18),17,accent)
	label("%d HP   %d MP" % [w.hero.hp,w.mana],left+Vector2(185,18),15)
	bar(left+Vector2(138,42),246,12,w.hero.hp/w.hero.max_hp,GREEN)
	bar(left+Vector2(138,60),246,7,w.mana/500,BLUE)
	var p := Vector2(size.x*0.5+62,37+inset.y)
	if size.x-2*inset.x < 1200:
		p = Vector2(size.x*0.5,140+inset.y)
	panel(Rect2(p-Vector2(149,22),Vector2(298,73)),INK,Color("526d88"))
	for i in 2:
		var q := p+Vector2(-98 if i==0 else 98,0)
		bar(q,75,8,w.cores[i].hp/w.cores[i].max_hp,TEAM[i])
	label("%02d:%02d"%[int(w.age/60),int(w.age)%60],p,19,GOLD)
	label("Wave %d  %.0fs   •   Relik %s"%[w.wave,w.wave_in,
		"%ds"%ceili(w.objective.timer) if w.objective.timer>0 else "aktif"],p+Vector2(0,29),16)
	for i in 4:
		panel(tool(i),INK,Color("7292ab"))
		label(["☰","AUTO" if w.aim.auto_target else "MANUAL","−","+"][i],tool(i).get_center(),18 if i==1 else 24,GOLD)
	var alert := ""
	if not w.threat.is_empty():
		alert = "⚠  Zon menara Crimson"
	elif not w.danger.is_empty():
		alert = "⚠  Serangan jungle"
	elif w.concealed and w.exposed<=0:
		alert = "Terlindung dalam semak"
	if alert:
		label(alert,Vector2(size.x*0.5,(210 if size.x-2*inset.x<1200 else 123)+inset.y),21,RED if alert.begins_with("⚠") else GREEN)
	if w.buff>0:
		label("Relik  +35%%   %ds"%ceili(w.buff),inset+Vector2(128,204),18,GOLD)
	if scene.message_left>0:
		label(scene.message,Vector2(size.x*0.5,size.y-91-inset.y),19,GOLD)

func controls() -> void:
	draw_circle(joy(),94,Color(INK,0.53))
	draw_arc(joy(),87,0,TAU,64,Color(BLUE,0.55),2,true)
	for i in 4:
		diamond(joy()+Vector2.from_angle(i*PI/2)*73,6,WHITE)
	var thumb: Vector2 = joy()+scene.pad.axis()*59
	draw_circle(thumb,34,Color("235574ce"))
	draw_arc(thumb,34,0,TAU,48,BLUE,2,true)
	for i in w.aim.specs.size():
		var b := button(i)
		var r := radius(i)
		var spec: Dictionary = w.aim.specs[i]
		var cd: float = w.aim.remaining[i]
		var tint := GOLD if i==0 or i==4 else accent
		if w.mana<spec.cost or cd>0:
			tint = Color("8a9bb5")
		draw_circle(b,r+5,INK)
		draw_circle(b,r,tint.darkened(0.75))
		draw_arc(b,r,0,TAU,56,tint,2.2,true)
		if cd>0:
			draw_arc(b,r-4,-PI/2,TAU*cd/spec.cd-PI/2,56,WHITE,4,true)
			label("%.1f"%cd,b,22)
		else:
			icon(b,r*0.44,i,tint)
		if i>0:
			label(w.aim.LABELS[i],b+Vector2(-r*0.75,r*0.72),16,GOLD)
			label(spec.name,b+Vector2(0,r+16),14,WHITE)
		else:
			label("ATK",b+Vector2(0,39),15,GOLD)

func icon(b: Vector2,r: float,i: int,c: Color) -> void:
	match i:
		0,3:
			for s in [-1,1]:
				draw_polyline([b+Vector2(-r,s*r*0.45),b+Vector2(0,s*r),b+Vector2(r,0)],c,3,true)
			diamond(b,r*0.57,c)
		1:
			draw_arc(b,r,0,TAU,6,c,3,true)
			diamond(b,r*0.72,c)
		2:
			for k in [-1,0,1]:
				diamond(b+Vector2(k*13,-abs(k)*6),r*0.67,c)
		4:
			for k in [-1,1]:
				draw_polyline([b+Vector2(k*r,-r),b+Vector2(k*r*0.8,r*0.3),b+Vector2(0,r)],c,4,true)
			diamond(b,r*0.8,c)

func preview() -> void:
	var aim = w.aim
	var spec: Dictionary = aim.specs[aim.slot]
	var a := project(w.hero.p)
	var goal: Vector2 = w.hero.p+aim.offset
	var b := project(goal)
	var c := GREEN if aim.valid else RED
	if spec.reach>0:
		ring(w.hero.p,spec.reach,Color(accent,0.85),0.04)
	if aim.valid:
		ring(goal,spec.size,c,0.18,2.6)
		draw_line(a,b,Color(INK,0.8),7,true)
		draw_dashed_line(a,b,c,3,10,true)
		diamond(b,10,GOLD)
	if not aim.world_cursor:
		draw_arc(aim.origin,aim.CANCEL,0,TAU,90,Color(RED,0.72),2,true)
		draw_circle(aim.origin+(scene.pad.last-aim.origin).limit_length(aim.STICK),15,c)
	label(spec.name+"  •  "+("Lepas untuk guna" if aim.valid else aim.reason),
		Vector2(size.x*0.5,size.y-inset.y-44),21,c)

func spawn() -> void:
	var t: float = 1-w.spawn_left/w.rules.spawn_seconds
	var p: Vector2 = w.hero.p
	ring(p,1.5+t,accent,0.1)
	ring(p,2.8-t*2.2,GOLD)
	for i in 12:
		var a := TAU*i/12+t*4
		var q := project(p+Vector2.from_angle(a)*(1.5+t),t*2.8)
		if scene.jester:
			diamond(q,13,GOLD if i%2 else PLUM)
		else:
			draw_arc(q,10,0,TAU,18,BLUE,2,true)
	label(("MARISA" if scene.jester else "HANA")+"   •   %.1f"%w.spawn_left,
		size*0.5-Vector2(0,147),27,accent)

func final_panel() -> void:
	if scene.finale<1.85:
		if scene.finale>=0.4:
			ring(scene.final_point,0.5+(scene.finale-0.4)*6,GOLD,0.09,4)
		return
	draw_rect(Rect2(Vector2.ZERO,size),Color("081021b9"))
	var center := size*0.5
	panel(Rect2(center-Vector2(302,158),Vector2(604,316)),INK,GOLD,30)
	label("N E X U S    S A G A",center-Vector2(0,108),17,GOLD)
	label("KEMENANGAN" if w.won else "KEKALAHAN",center-Vector2(0,45),47,GREEN if w.won else RED)
	label("Wave %d   /   %02d:%02d"%[w.wave,int(w.age/60),int(w.age)%60],center+Vector2(0,13),22)
	for replay in [true,false]:
		var r := result_button(replay)
		panel(r,GOLD if replay else INK,GOLD)
		label("Main semula" if replay else "Pilih hero",r.get_center(),21,INK if replay else GOLD,false)

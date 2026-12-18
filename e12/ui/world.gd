extends "res://e12/ui/chrome.gd"
## Projected combat information. Effects and actors stay in the 3D scene.
const Terrain = preload("res://e12/terrain.gd")
const TEAM = [BLUE,RED,GOLD]
var scene
var w
var inset := Vector2.ZERO
var accent := BLUE
var outcome := ""
var response := ""
var response_left := 0.0
var response_at := Vector2.ZERO

func project(p: Vector2,h := 0.1) -> Vector2:
	return scene.camera.unproject_position(Vector3(p.x,Terrain.height(p)+h,p.y))

func ring(pos: Vector2,r: float,c: Color,fill := 0.0,thick := 2.0) -> void:
	if r<=0:
		return
	var center := project(pos)
	var rad: float = size.y*r/scene.camera.size
	if not Rect2(Vector2.ZERO,size).grow(rad+12).has_point(center):
		return
	var path := PackedVector2Array()
	var steps := 64 if rad>110 else 32
	for i in steps:
		path.append(project(pos+Vector2.from_angle(i*TAU/steps)*r))
	if fill>0:
		draw_colored_polygon(path,Color(c,fill))
	path.append(path[0])
	draw_polyline(path,Color(SHADOW,c.a*0.54),thick+2,true)
	draw_polyline(path,c,thick,true)

func bar(p: Vector2,length: float,h: float,amount: float,color: Color,parts := 0) -> void:
	var a := (p-Vector2(length,h)*0.5).round()
	var extent := Vector2(length*clampf(amount,0,1),h)
	draw_rect(Rect2(a-Vector2(2,2),Vector2(length+4,h+4)),SHADOW)
	if extent.x>0:
		draw_rect(Rect2(a,extent),color.darkened(0.29))
		draw_rect(Rect2(a,Vector2(extent.x,ceilf(h*0.65))),color)
		if h>=7:
			draw_rect(Rect2(a,Vector2(extent.x,1)),Color(WHITE,0.69))
	for k in range(1,parts):
		draw_rect(Rect2(a+Vector2(length*k/parts,0),Vector2(1,h)),Color(SHADOW,0.62))

func zones() -> void:
	for tower in w.towers:
		if tower.hp<=0 or tower.team==0 or tower.p.distance_to(w.hero.p)>tower.reach+6.0:
			continue
		var hot: bool = tower.p.distance_to(w.hero.p)<=tower.reach
		var pulse := 0.5+0.5*sin(9*w.age)
		ring(tower.p,tower.reach,Color(RED,0.95 if hot else 0.63),0.06+0.05*pulse if hot else 0.025,3.0)
		if hot:
			var dir: Vector2 = tower.p.direction_to(w.hero.p)
			var tip := project(w.hero.p-dir*1.34)
			draw_line(project(tower.p,2.5),tip,Color(RED,0.75),1.8,true)
			diamond(tip,7,RED)
	for camp in w.camps:
		if camp.timer>0 and camp.timer<=3:
			var p := project(camp.p)
			if Rect2(Vector2.ZERO,size).has_point(p):
				ring(camp.p,1.6+0.16*sin(8*w.age),GOLD,0.09)
				label("%.1f"%camp.timer,p,20,GOLD)
		elif camp.wind>0 and not camp.mob.is_empty():
			var m: Dictionary = camp.mob
			ring(m.p,m.reach,RED,0.2,3.0)
			ring(m.p,m.reach*maxf(0.02,1-camp.wind/0.62),GOLD,0.09)
			label("!",project(m.p,2.6),32,RED)

func mask(at: Vector2,level: int) -> void:
	# Crescent, horned and full masks use different silhouettes and eye slits.
	var c: Color = [BLUE,PLUM,GOLD][level]
	draw_circle(at,11,SHADOW)
	match level:
		0:
			draw_colored_polygon([at+Vector2(-9,-5),at+Vector2(0,-2),at+Vector2(9,-5),
				at+Vector2(5,4),at+Vector2(0,2),at+Vector2(-5,4)],c)
		1:
			draw_colored_polygon([at+Vector2(-9,-9),at+Vector2(-3,-3),at+Vector2(0,-8),
				at+Vector2(3,-3),at+Vector2(9,-9),at+Vector2(6,3),at+Vector2(0,7),at+Vector2(-6,3)],c)
		2:
			draw_colored_polygon([at+Vector2(-9,-4),at+Vector2(0,-9),at+Vector2(9,-4),
				at+Vector2(6,5),at+Vector2(0,10),at+Vector2(-6,5)],c)
			diamond(at+Vector2.UP*5,3,INK)
			draw_line(at+Vector2(-2,5),at+Vector2(2,5),INK,1.4,true)
	for s in [-1,1]:
		draw_line(at+Vector2(2*s,1),at+Vector2(6*s,-1-level*0.5),INK,2.4,true)

func badges(u: Dictionary,p: Vector2) -> void:
	var at := p
	if u.marks>0:
		for i in u.marks:
			mask(at+Vector2((2*i-u.marks+1)*11,0),i)
		at.y -= 26
	if u.sight>0:
		var off := Vector2(width(txt("sight"),15)*0.5+4,0)
		label(txt("sight"),at+Vector2(12,0),15,GOLD)
		diamond(at-off,8,WHITE,1.33)
		draw_circle(at-off,5,INK)
		draw_circle(at-off,2.5,PLUM)
		at.y -= 21
	# Persistent slows yield to shorter disabling effects while both are active.
	if u.stun>0 or u.root>0 or u.slow>0:
		var state := "stun" if u.stun>0 else ("root" if u.root>0 else "slow")
		var color := GOLD if state=="stun" else BLUE
		label(txt(state),at,15,color)
		if u.air>0:
			for s in [-1,1]:
				draw_line(at+Vector2(s*6,-11),at+Vector2(0,-16),GOLD,2.5,true)
		if u.slow>0:
			for k in 2:
				var b := project(u.p)+Vector2(0,13+k*6)
				draw_polyline([b+Vector2(-8,-4),b,b+Vector2(8,-4)],BLUE,2.2,true)

func units() -> void:
	var bounds := Rect2(Vector2.ZERO,size)
	var lock: Dictionary = w.aim.target if w.aim.slot>=0 else w.locked
	if scene.pad.basic_held and w.aim.slot<0:
		lock = w.pick_target(w.aim.specs[0].reach)
	for u in w.units:
		if u.hp<=0 or not w.visible_enemy(u):
			continue
		# The arrival animation lifts the hero above the normal bar anchor.
		if u.kind=="hero" and w.spawn_left>0:
			continue
		var p: Vector2 = scene.camera.unproject_position(scene.actors.anchor(u))
		if not bounds.has_point(p):
			continue
		var selected: bool = lock.get("id")==u.id
		if selected:
			var r: float = u.radius+0.36
			ring(u.p,r,GOLD,0.065,2.7)
			for j in 4:
				var dir := Vector2.from_angle(j*TAU/4)
				var center := project(u.p+dir*(r+0.18+0.07*sin(8*w.age)))
				diamond(center,7,GOLD)
		if u.kind=="hero":
			bar(p,112,9,u.hp/u.max_hp,GREEN,6)
			bar(p+Vector2(0,10),112,4,w.mana/500,BLUE)
			diamond(p-Vector2(63,0),9,accent)
			diamond(p-Vector2(63,0),5,INK)
			continue
		var n := 111 if u.structure else (86 if u.kind=="guardian" else (52 if u.team==2 else 29))
		var color: Color = TEAM[u.team]
		bar(p,n,8 if u.structure else (6 if u.team==2 else 4),u.hp/u.max_hp,color,4 if u.structure else 0)
		if selected:
			diamond(p+Vector2(n*0.5+10,0),8,GOLD)
		if u.kind=="guardian" and not (u.marks>0 or u.stun>0 or u.slow>0):
			label(txt("guardian"),p-Vector2(0,19),15,GOLD)
		if u.team==2 and u.cd>0:
			bar(p+Vector2(0,8),n,2,1-u.cd/u.rate,RED)
		if u.marks>0 or u.slow>0 or u.root>0 or u.stun>0:
			badges(u,p-Vector2(0,19))
	var echo: Dictionary = w.arsenal.echo
	if not echo.is_empty():
		var p := project(echo.p,3.0)
		bar(p,68,6,echo.hp/echo.max_hp,PLUM)
		bar(p+Vector2(0,8),68,3,echo.time/4,GOLD)
	for effect in w.fx:
		if effect.kind!="damage" or (effect.code!="hero" and (effect.team==0 or effect.p.distance_to(w.hero.p)>1.7)):
			continue
		var pos := project(effect.p,1.8)+Vector2(24,-46*(1-effect.time/0.36))
		var c := GOLD if effect.code=="hero" else RED
		label(str(ceili(effect.amount)),pos,23,Color(c,minf(1,effect.time*12)))

func feedback(code: String,result: String,point: Vector2) -> void:
	# Ordinary basic hits already produce a damage number.
	if code=="A" and result=="hit":
		return
	# A previous mode notice must not mask cancellation after an interruption.
	if result=="cancelled":
		scene.message_left = 0.0
	outcome = result
	response = code
	response_left = 0.73
	response_at = point

func ribbon(s: String,p: Vector2,c: Color,px := 18) -> void:
	var extent := Vector2(width(s,px)+66,px+19)
	panel(Rect2(p-extent*0.5,extent),Color("060e20e6"),Color(c,0.84),extent.y*0.4,0.09)
	for side in [-1,1]:
		diamond(p+Vector2(side*(extent.x*0.5-17),0),6,c)
	label(s,p,px,c)

func landing(p: Vector2,color: Color) -> void:
	for i in 4:
		var a := i*PI*0.5+0.15
		draw_arc(p,18,a,a+1.21,8,color,2.7,true)
	diamond(p,10,SHADOW)
	diamond(p,8,GOLD if color!=RED else RED)

func aim_preview() -> void:
	var aim = w.aim
	var spec: Dictionary = aim.specs[aim.slot]
	var start := project(w.hero.p)
	var goal: Vector2 = w.hero.p+aim.offset
	var c := GREEN if aim.valid else RED
	if spec.reach>0:
		ring(w.hero.p,spec.reach,Color(accent,0.95),0.05,2.6)
	if not aim.valid and aim.world_cursor and aim.dragged:
		goal = scene.ground(scene.pad.last)
	if aim.valid or (aim.dragged and goal!=w.hero.p):
		# Mirror leaves its blast at the origin, not at the dash landing.
		if spec.code=="F":
			ring(w.hero.p,spec.size,PLUM,0.08)
		var hit_size: float = 0.62 if spec.code=="F" else spec.size
		ring(goal,hit_size,c,0.15,2.9)
		var dest := project(goal)
		if start.distance_to(dest)>3:
			draw_line(start,dest,Color(INK,0.68),7,true)
			draw_dashed_line(start,dest,c,2.8,11,true)
			var dir := start.direction_to(dest)
			for i in 3:
				var at := start.lerp(dest,fmod(i+w.age*1.8,3.0)/3)
				var tip := at+dir*6
				draw_polyline([at+dir.orthogonal()*5,tip,at-dir.orthogonal()*5],WHITE,2.4,true)
		landing(dest,c)
	if not aim.world_cursor:
		var center: Vector2 = aim.origin
		var touch: Vector2 = center+(scene.pad.last-center).limit_length(aim.STICK)
		draw_arc(center,aim.CANCEL,0,TAU,86,Color(RED,0.82),2.4,true)
		draw_arc(center,aim.STICK,0,TAU,64,Color(c,0.8),1.6,true)
		draw_line(center,touch,c,5,true)
		draw_circle(touch,20,SHADOW)
		draw_circle(touch,16,c)
	var name_text := txt(spec.code)
	if spec.cost>0:
		name_text += "   %d MP"%spec.cost
	ribbon(name_text+"   ·   "+(txt("release") if aim.valid else txt(aim.reason)),
		Vector2(size.x*0.5,size.y-inset.y-48),c)

func cast_status() -> void:
	var at := Vector2(size.x*0.5,size.y-inset.y-65)
	if w.aim.slot>=0:
		aim_preview()
	elif scene.message_left>0:
		ribbon(txt(scene.message),at,GOLD)
	elif response_left>0:
		var c := GREEN if outcome=="hit" else RED
		ribbon(txt(response)+"   ·   "+txt(outcome),at,c)
		if outcome=="miss":
			var p := project(response_at)
			for i in [-1,1]:
				draw_line(p+Vector2(9,i*9),p-Vector2(9,i*9),c,3.5,true)

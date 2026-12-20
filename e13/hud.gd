extends "res://e13/combat/panels.gd"
## Keep targeting and cast feedback on E12's world projection and controls.
const Safe = preload("res://e13/safe.gd")
const ANCHORS := [Vector2(139,135),Vector2(312,113),Vector2(322,257),Vector2(243,376),Vector2(104,416)]
var active_tool := -1
var tool_left := 0.0
var zoom_left := 0.0
var hit_confirm := 0.0

func _ready() -> void:
	super()
	process_mode = PROCESS_MODE_ALWAYS
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	accent = ROSE if scene.jester else ICE

func feedback(code: String, result: String, point: Vector2) -> void:
	super(code,result,point)
	# Confirm a basic attack on impact, not on button press.
	if code=="A" and result=="hit":
		hit_confirm = 0.16

func _process(dt: float) -> void:
	if get_tree().paused:
		queue_redraw()
		return
	super(dt)
	hit_confirm = maxf(0,hit_confirm-dt)
	tool_left = maxf(0,tool_left-dt)
	zoom_left = maxf(0,zoom_left-dt)

func update_inset() -> void:
	var safe := Safe.insets(get_viewport())
	area = Rect2(Vector2(safe.x,safe.y),size-Vector2(safe.x+safe.z,safe.y+safe.w))
	inset = Vector2(safe.x,safe.w) # inherited map and joystick use the left edge

func joy() -> Vector2:
	return Vector2(area.position.x+148,area.end.y-146)

func button(i: int) -> Vector2:
	return area.end-ANCHORS[i]

func tool(i: int) -> Rect2:
	var at := Vector2(area.end.x-16,area.position.y+16)
	return Rect2(at-Vector2([58,244,312,380,126][i],0),Vector2(108 if i==1 else 58,56))

func flash_tool(i: int) -> void:
	active_tool = i
	tool_left = 0.23

func map_box() -> Rect2:
	return Rect2(area.position+Vector2(14,13),Vector2(224,156))

func vitals_box() -> Rect2:
	return Rect2(area.position+Vector2(14,181),Vector2(257,89))

func map_point(p: Vector2) -> Vector2:
	return map_box().get_center()+p*MAP_SCALE

func minimap() -> void:
	# Keep the E12 lanes, vision rules and camp icons. The pale rectangle
	# tracks the camera's ground footprint, clipped to the map.
	var saved := inset
	inset = area.position
	super()
	inset = saved
	var extent: Vector2 = Vector2(size.x/size.y,1.0/cos(deg_to_rad(34)))*scene.camera.size*MAP_SCALE
	var footprint := Rect2(map_point(scene.camera.focus)-extent*0.5,extent)
	draw_rect(footprint.intersection(map_box().grow(-3)),Color(WHITE,0.69),false,1.4,true)
	for trap in w.arsenal.traps:
		diamond(map_point(trap.p),4,ROSE,1)
	if not w.arsenal.echo.is_empty():
		draw_arc(map_point(w.arsenal.echo.p),6,0,TAU,24,ROSE,2,true)

func resources() -> void:
	var box := vitals_box()
	var p := box.position
	panel(box,NAVY,Color(SUN,0.78),11)
	portrait(Rect2(p+Vector2(8,12),Vector2(64,64)))
	var hp: float = w.hero.hp/w.hero.max_hp
	var danger := RED if hp<0.25 else GREEN
	label(txt(hero_name).to_upper(),p+Vector2(161,17),18,accent,true,true)
	for i in 2:
		var at := p+Vector2(161,42+24*i)
		var text := "%d / %d HP"%[ceili(w.hero.hp),int(w.hero.max_hp)] if i==0 else "%d / 500 MP"%int(w.mana)
		bar(at,165,19,hp if i==0 else w.mana/500,danger if i==0 else ICE,0)
		draw_rect(Rect2(at-Vector2(83,10),Vector2(166,20)),Color(INK,0.23))
		label(text,at,15)
	if w.hero.hit>0 and hp>0:
		var pulse := 0.64 if Prefs.reduced else float(w.hero.hit)
		draw_rect(Rect2(p+Vector2(77,31),Vector2(168,22)),Color(RED,pulse),false,3)
	if hp<0.25 and hp>0:
		var alpha := 0.40 if Prefs.reduced else 0.34+0.14*sin(w.age*7)
		draw_rect(Rect2(Vector2.ZERO,size),Color(RED,alpha),false,16)
	if w.buff>0:
		ribbon("%s   +35%%   %ds"%[txt("relic"),ceili(w.buff)],box.get_center()+Vector2(0,72),GOLD,16)

func tower_glyph(p: Vector2, color: Color) -> void:
	for x in [-6,0,6]:
		draw_rect(Rect2(p+Vector2(x-2,-9),Vector2(4,5)),color)
	draw_rect(Rect2(p+Vector2(-8,-5),Vector2(16,4)),color)
	draw_rect(Rect2(p+Vector2(-6,-1),Vector2(12,8)),color)
	draw_rect(Rect2(p+Vector2(-8,7),Vector2(16,2)),color)
	draw_rect(Rect2(p+Vector2(-2,2),Vector2(4,7)),NAVY)

func score() -> void:
	var p := Vector2(area.get_center().x,area.position.y+41)
	if area.size.x<1216:
		p.y += 60
	var box := Rect2(p-Vector2(208,30),Vector2(416,60))
	panel(box.grow(3),SHADOW,Color(SUN,0.42),20,0)
	panel(box,NAVY,SUN,18,0.09)
	for team in 2:
		var s := team*2-1
		var color: Color = TEAM[team]
		var crystal := p+Vector2(s*183,0)
		diamond(crystal,16,color)
		diamond(crystal,12,color.darkened(0.59))
		star(crystal,8,WHITE)
		var ratio := Score.core(w,team)
		bar(p+Vector2(s*137,10),57,9,ratio,color,3)
		label("%d%%"%ceili(100*ratio),p+Vector2(s*137,-9),16,color)
		tower_glyph(p+Vector2(s*88,1),color)
		label(str(Score.towers(w,team)),p+Vector2(s*62,0),28,color,true,true)
	label(clock_text(),p,24,GOLD)
	panel(Rect2(p+Vector2(-176,30),Vector2(352,35)),NAVY,Color(SUN,0.65),11)
	label("%s %d  ·  %ds"%[txt("wave"),w.wave,ceili(w.wave_in)],p+Vector2(-75,47),16)
	star(p+Vector2(20,47),6,SUN)
	var timer: String = "%ds"%ceili(w.objective.timer) if w.objective.timer>0 else txt("alive")
	label(txt("relic")+"  "+timer,p+Vector2(94,47),16,GOLD)
	var warning := ""
	if not w.threat.is_empty():
		warning = "tower"
	elif not w.danger.is_empty():
		warning = "danger"
	elif w.hero.hp>0 and w.hero.hp<w.hero.max_hp*0.25:
		warning = "low"
	elif w.concealed and w.exposed<=0:
		warning = "brush"
	if warning and w.spawn_left<=0 and w.respawn<=0:
		var safe := warning=="brush"
		ribbon(("" if safe else "!   ")+txt(warning),p+Vector2(0,97),GREEN if safe else RED,19)

func tools() -> void:
	for i in 5:
		var box := tool(i)
		var p := box.get_center()
		var hot := box.has_point(pointer) or (tool_left>0 and i==active_tool)
		var color := ICE if hot else GOLD
		panel(box,Color("113452") if hot else NAVY,color if hot else EDGE,11)
		match i:
			0:
				for s in [-1,1]:
					draw_rect(Rect2(p+Vector2(s*6-3,-11),Vector2(6,22)),color)
			1: label(txt("auto" if w.aim.auto_target else "manual"),p,18,color)
			2,3:
				draw_line(p-Vector2(11,0),p+Vector2(11,0),color,3,true)
				if i==3:
					draw_line(p-Vector2(0,11),p+Vector2(0,11),color,3,true)
			4:
				draw_arc(p,10,0,TAU,32,color,3,true)
				draw_circle(p,4,color)
				for k in 8:
					var dir := Vector2.from_angle(k*TAU/8)
					draw_line(p+dir*10,p+dir*15,color,4.6,true)
	if zoom_left>0:
		ribbon("%s   %d%%"%[txt("zoom"),roundi(1800/scene.camera.preferred)],tool(3).get_center()+Vector2(34,57),GOLD,16)

func skill(i: int) -> void:
	var b := button(i)
	var r := radius(i)
	var cd: float = w.aim.remaining[i]
	var ready_now: bool = cd<=0 and w.mana>=w.aim.specs[i].cost
	var held: bool = scene.pad.basic_held if i==0 else w.aim.slot==i
	var tint := GOLD if i==0 or i==4 else accent
	if ready_now and (held or pointer.distance_to(b)<r+4):
		aura(b,r+38,Color(tint,0.8))
		draw_arc(b,r+9,0,TAU,70,tint,2.5,true)
	super(i)
	if i==0 and hit_confirm>0:
		var pulse := 0.70 if Prefs.reduced else hit_confirm/0.16
		draw_arc(b,r+4,0,TAU,44,Color(WHITE,pulse),3.0,true)
	if ready_now and i!=0:
		star(b+Vector2.UP*(r+3),7,tint)
		if i==4:
			for k in [-1,1]:
				draw_arc(b,r+10,k*PI/2+PI/2-0.62,k*PI/2+PI/2+0.62,20,GOLD,2,true)
	if i!=0:
		var s := txt(w.aim.specs[i].code)
		var mid := b+Vector2(0,r+21)
		var ext := Vector2(width(s,16)+23,25)
		panel(Rect2(mid-ext*0.5,ext),Color("051126dd"),Color(tint,0.41),7)
		label(s,mid,16,WHITE)

func _draw() -> void:
	if w.ended:
		if scene.finale>=1.85:
			result()
		return
	if get_tree().paused:
		if not scene.overlay:
			paused_panel()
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
	if w.spawn_left>0 or w.respawn>0:
		countdown()

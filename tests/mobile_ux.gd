extends SceneTree
## Inject real InputEventScreenTouch/Drag events in a displaced logical safe
## rectangle, leaving Android's native dispatch for the separate device check.
const Fit := preload("res://roster/safe_area.gd")
var checks := 0
var errors: Array[String] = []
var safe := Rect2(83,35,1430,730)
var shots := ""

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, title: String) -> void:
	checks += 1
	if not ok:
		errors.append(title)
		push_error(title)

func wait_steps(n := 6) -> void:
	for step in n:
		await physics_frame

func touch(pos: Vector2, down: bool, finger := 1) -> void:
	var ev := InputEventScreenTouch.new()
	ev.pressed = down
	ev.index = finger
	ev.position = pos
	root.push_input(ev,true)

func tap(pos: Vector2) -> void:
	touch(pos,true)
	touch(pos,false)

func drag(pos: Vector2, finger := 2) -> void:
	var ev := InputEventScreenDrag.new()
	ev.index = finger
	ev.position = pos
	root.push_input(ev,true)

func nav():
	for child in current_scene.get_children():
		if child is CanvasLayer:
			return child
	return null

func capture(label: String) -> void:
	if not shots.is_empty():
		await RenderingServer.frame_post_draw
		check(root.get_texture().get_image().save_png(shots.path_join(label+".png")) == OK,label)

func buttons_ok(buttons: Array) -> void:
	for i in buttons.size():
		check(safe.encloses(buttons[i]),"button bounds %d" % i)
		for j in i:
			check(not buttons[i].intersects(buttons[j]),"buttons %d/%d overlap" % [i,j])

func pick(index: int) -> void:
	var menu = current_scene
	check(menu.name=="HeroSelect","menu")
	var offset: Vector2 = menu._origin()
	check(safe.has_point(menu.card(index).get_center()+offset), "card safe")
	tap(menu.card(index).get_center()+offset)
	check(menu.picked==index, "pick "+str(index))
	tap(menu.START.get_center()+offset)
	await wait_steps(8)
	check(current_scene.name==["HanaMatch","MarisaMatch"][index], "enter")
	check(nav().hud.get_global_rect().is_equal_approx(safe),"logical HUD rectangle")

func hana_test() -> void:
	await pick(0)
	var a = current_scene.arena
	var controls = a.hud.controls
	var rects := [nav().button.get_global_rect()]
	for item in nav().extra:
		rects.append(item.get_global_rect())
	buttons_ok(rects)
	await capture("hana")
	for index in [2,3,1]:
		tap(rects[index+1].get_center())
		await process_frame
		await physics_frame
		check(current_scene.view==index-1,"Hana camera")
		if index == 2:
			await capture("hana_duel")
			check(a.camera.h_offset>1.4,"Hana duel framing")
		else:
			check(is_zero_approx(a.camera.h_offset),"Hana normal framing")
	var start: Vector3 = a.hero.position
	var origin: Vector2 = controls.center()+safe.position
	touch(origin,true,2)
	drag(origin+Vector2(75,0))
	await wait_steps(7)
	tap(controls.action_pos(1)+safe.position)
	await wait_steps(2)
	check(a.hero.remaining[1]>0 and a.guardian.health<600, "pulse while moving")
	check(controls.stick_id==2 and a.hero.position.distance_to(start)>0.35,"Hana stick")
	touch(origin,false,2)
	for index in [0,2,3]:
		if index==3:
			a.hero.damage(75)
		tap(controls.action_pos(index)+safe.position)
		await wait_steps(3)
		check(a.hero.remaining[index]>0,"Hana button "+str(index))
	tap(rects[1].get_center())
	await wait_steps(8)
	check(current_scene.arena.guardian.health==600,"Hana reset")
	tap(nav().button.get_global_rect().get_center())
	await wait_steps(8)

func marisa_test() -> void:
	await pick(1)
	var m = current_scene.bridge
	var ui = nav().hud
	var g = m.game
	var rects := [nav().button.get_global_rect()]
	for index in 3:
		var tab: Rect2 = ui.tab(index)
		tab.position += safe.position
		rects.append(tab)
	for index in 2:
		rects.append(Rect2(Vector2(safe.size.x-275+130*index,14)+safe.position,Vector2(122,45)))
	for index in 5:
		var center: Vector2 = ui.button(index)+safe.position
		var half: Vector2 = Vector2.ONE*(ui.radius(index)+7)
		rects.append(Rect2(center-half,half*2))
	var mode: Rect2 = ui.target_button()
	mode.position += safe.position
	rects.append(mode)
	rects.append(Rect2(ui.cancel_pos()+safe.position-Vector2(60,60),Vector2(120,120)))
	buttons_ok(rects)
	for index in [2,3,1]:
		tap(rects[index].get_center())
		await process_frame
		await physics_frame
		check(m.view==index-1,"Marisa camera "+str(index))
		if index!=1:
			await capture("camera_"+str(index))
		if index == 2:
			check(m.camera.h_offset > 1,"Marisa duel framing")
			tap(ui.position+ui.project(g.guard.p,1.2))
			check(is_same(m.locked,g.guard),"target at offset view")
			tap(ui.target_button().get_center()+ui.position)
		else:
			check(is_zero_approx(m.camera.h_offset),"Marisa normal framing")
	var origin: Vector2 = ui.pivot()+safe.position
	touch(origin,true,2)
	drag(origin+Vector2(28,0))
	await wait_steps()
	check(m.hero.state=="Walk","walk")
	await capture("marisa")
	drag(origin+Vector2(81,0))
	await wait_steps()
	check(m.hero.state=="Run","run")
	tap(rects[10].get_center())
	check(m.hero.stick.length()>0.8,"second finger did not stop stick")
	touch(origin,false,2)
	await wait_steps(28)
	check(g.guard.hp==510 and g.guard.hits==1, "one touch strike")
	tap(rects[4].get_center())
	await wait_steps(2)
	check(g.enemies.size()==3,"add dummy")
	var dummy: Dictionary = g.enemies[2]
	touch(rects[7].get_center(),true)
	drag(rects[7].get_center()+Vector2(68,-24),1)
	await wait_steps(32)
	await capture("aim")
	touch(ui.cancel_pos()+safe.position,false)
	check(g.mana==500 and g.cooldown("E")==0 and not ui.aiming(),"cancel")
	var point: Vector2 = m.camera.unproject_position(Vector3(dummy.p.x,0.06,dummy.p.y))
	tap(point)
	check(m.pinned and m.point.distance_to(dummy.p)<0.04,"ground mapping")
	tap(rects[6].get_center())
	await wait_steps(24)
	check(g.active(dummy,"stun") and dummy.marks==1 and g.cooldown("Q")>440,"trap")
	tap(rects[7].get_center())
	await wait_steps(41)
	check(dummy.hp==3200 and dummy.marks==2 and g.mana==460,"dynamite")
	tap(rects[9].get_center())
	await wait_steps(59)
	check(g.mana==310 and dummy.marks==3 and g.active(dummy,"air") and g.active(dummy,"sight") and g.in_zone(dummy), "horn + passive")
	await capture("horn")
	tap(rects[8].get_center())
	await wait_steps(7)
	check(m.clone.visible and g.mana==250 and g.cooldown("F")>700,"mirror")
	check(m.sound.channels.size()==15 and m.sound.voice.stream==null,"audio")
	check(m.sound.voice_slots.size()==11 and m.sound.voice_slots.values().all(func(value):return value==null), "voice slots")
	tap(rects[5].get_center())
	await wait_steps(9)
	check(current_scene.bridge.game.mana==500 and current_scene.bridge.game.ready_at.is_empty(), "reset")
	await aim_test()
	tap(nav().button.get_global_rect().get_center())
	await wait_steps(8)
	check(current_scene.name=="HeroSelect","return")

func aim_test() -> void:
	var m = current_scene.bridge
	var ui = nav().hud
	var g = m.game
	var select: Vector2 = ui.target_button().get_center()+ui.position
	var body: Vector2 = ui.project(g.guard.p,1.3)+ui.position
	tap(body)
	check(m.pinned and is_same(m.locked,g.guard),"lock enemy by body")
	var old: Vector2 = g.guard.p
	g.guard.p += Vector2(0.25,0.05)
	check(m.goal()==g.guard.p and m.point!=old,"track moving enemy")
	g.guard.p = old
	tap(select)
	check(not m.pinned,"unlock button")
	tap(select)
	check(is_same(m.locked,g.guard),"lock nearest")
	g.guard.hidden = true
	m.goal()
	check(not m.pinned,"lose invisible target")
	g.guard.hidden = false
	tap(body)
	tap(body)
	check(not m.pinned,"tap twice to clear")
	var spot: Vector2 = ui.project(Vector2(-4,3),0.06)+ui.position
	tap(spot)
	check(m.pinned and m.locked.is_empty() and m.point.distance_to(Vector2(-4,3))<0.01,"fixed pin")
	tap(select)
	var stick: Vector2 = ui.pivot()+ui.position
	var q: Vector2 = ui.button(0)+ui.position
	var e: Vector2 = ui.button(1)+ui.position
	var f: Vector2 = ui.button(2)+ui.position
	var r: Vector2 = ui.button(3)+ui.position
	var attack: Vector2 = ui.button(4)+ui.position
	# Canceled system input, losing focus and sliding to cancel must
	# never create a deferred cast on the next release.
	touch(q,true)
	var stop := InputEventScreenTouch.new()
	stop.index = 1
	stop.canceled = true
	stop.position = q
	root.push_input(stop,true)
	touch(q,false)
	check(ui.skill=="" and g.ready_at.is_empty(),"OS cancel")
	touch(stick,true,2)
	drag(stick+Vector2(60,0))
	touch(f,true)
	drag(f+Vector2(-26,-56),1)
	check(ui.dragging() and is_equal_approx(ui.destination().distance_to(g.pos),5.5),"dash preview")
	m.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	touch(f,false)
	check(ui.pointer==-2 and ui.skill=="" and m.hero.stick==Vector2.ZERO and g.ready_at.is_empty(),"focus cancel")
	# Right edge and bottom edge: full range before the thumb hits the bezel.
	touch(r,true)
	drag(r+Vector2(66,0),1)
	check(is_equal_approx(g.pos.distance_to(ui.destination()),8.0),"right edge full throw")
	touch(ui.cancel_pos()+ui.position,false)
	touch(q,true)
	drag(q+Vector2(0,85),1)
	check(is_equal_approx(ui.destination().y,g.LIMIT.y),"bottom edge reaches arena bound")
	touch(ui.cancel_pos()+ui.position,false)
	tap(ui.tab(2).get_center()+ui.position)
	touch(stick,true,2)
	drag(stick+Vector2(43,0))
	touch(e,true)
	var end := e+Vector2(78,-17)
	drag(end,1)
	var before: Vector2 = g.pos
	await wait_steps(24)
	check(m.view==2 and m.camera.size>14 and g.pos.distance_to(before)>0.35,"close camera opens while moving")
	var expected: Vector2 = ui.destination()
	check(safe.has_point(ui.project(expected)+ui.position),"preview in safe area")
	var dir: Vector2 = ui.project(g.pos).direction_to(ui.project(expected))
	check(dir.dot((end-e).normalized())>0.995,"preview follows screen axis")
	touch(end,false)
	check(g.mana==460 and g.pending.get("p")==expected and ui.pointer==2,"one cast at preview, independent stick")
	touch(stick,false,2)
	await wait_steps(42)
	check(absf(m.camera.size-3.9)<0.01 and m.view==2,"zoom restores")
	tap(e)
	check(g.mana==460 and g.pending.is_empty(),"no duplicated cooldown cast")
	tap(ui.tab(0).get_center()+ui.position)
	var hits: int = g.guard.hits
	touch(attack,true)
	await wait_steps(82)
	check(g.guard.hits==hits+2,"hold repeats on cooldown")
	touch(attack,false)
	await wait_steps(49)
	check(g.guard.hits==hits+2,"release ends repeat")
	touch(f,true)
	drag(f+Vector2(113,0),1)
	var dash: Vector2 = ui.destination()
	touch(f+Vector2(113,0),false)
	check(g.dash.get("to")==dash and g.mana==400,"aimed dash agrees with preview")
	await wait_steps(17)
	check(g.pos.distance_to(dash)<0.01,"dash arrival")
	for canvas in [Vector2(1280,720),Vector2(1600,720),Vector2(1280,960)]:
		safe = Rect2(Vector2.ZERO,canvas)
		root.set_meta(&"mobile_safe_test",safe)
		nav()._layout()
		var boxes := [nav().button.get_global_rect(),ui.target_button(),ui.utility(0),ui.utility(1)]
		for i in 3:
			boxes.append(ui.tab(i))
		for i in 5:
			var half: Vector2 = Vector2.ONE*(ui.radius(i)+7)
			boxes.append(Rect2(ui.button(i)-half,half*2))
		boxes.append(Rect2(ui.pivot()-Vector2(132,132),Vector2(264,264)))
		buttons_ok(boxes)

func run() -> void:
	if not OS.get_cmdline_user_args().is_empty():
		shots=OS.get_cmdline_user_args()[0]
	root.content_scale_size = Vector2i(1600,800)
	root.size = Vector2i(1600,800)
	root.set_meta(&"mobile_safe_test",safe)
	check(Fit.from_pixels(Vector2(2400,1200),Rect2(120,45,2220,1095),Vector2(1600,800))==Rect2(80,30,1480,730),"pixel conversion")
	check(Fit.from_pixels(Vector2(1280,720),Rect2(),Vector2(1280,720))==Rect2(0,0,1280,720),"empty safe fallback")
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await wait_steps(8)
	await capture("menu")
	await hana_test()
	await marisa_test()
	# The simulated clock can run ahead of the real mixer. Give queued stop
	# requests and deferred scene frees time to complete before quitting.
	unload_current_scene()
	for i in 26:
		OS.delay_msec(10)
		await process_frame
	print("Mobile UX checks=",checks," errors=",errors)
	quit(int(not errors.is_empty()))

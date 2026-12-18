extends SceneTree
const Battle = preload("res://e11/battle.gd")
var total := 0
var failures := []
var finishes := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, description: String) -> void:
	total += 1
	print("PASS " if ok else "FAIL ",description)
	if not ok:
		failures.append(description)

func fresh():
	var w := Battle.new()
	w.start(true)
	w.spawn_left = 0
	w.hero.p = Vector2.ZERO
	return w

func cast(w,slot: int,drag: Vector2) -> bool:
	return w.aim.begin(w,slot,3,Vector2.ZERO) and w.aim.release(w,3,drag)

func test_casts() -> void:
	var w = fresh()
	check(not cast(w,1,Vector2.ZERO) and w.arsenal.traps.is_empty(),"no default trap or auto cast without target")
	w.aim.auto_target = false
	check(not cast(w,2,Vector2(160,0)) and w.mana==500 and w.aim.remaining[2]==0,"outside joystick cancels at zero cost")
	check(not cast(w,1,Vector2.ZERO),"manual requires a direction")
	w.mana = 5
	check(not cast(w,2,Vector2.RIGHT*78),"insufficient mana blocked")
	w.mana = 500
	check(cast(w,2,Vector2(55.2,73.6)),"untargeted projectile on manual vector")
	var shot = w.arsenal.shots[0]
	check(shot.goal.is_equal_approx(Vector2(4.5,6)),"predicted landing matches aim")
	w.arsenal.step(w,0.1)
	check(shot.p.is_equal_approx(Vector2(0.9,1.2)),"dynamite follows trajectory")
	var victim = w.add_unit("melee",1,shot.goal)
	w.arsenal.step(w,0.45)
	check(w.arsenal.shots.is_empty() and victim.hp==10,"explosion at selected impact")
	check(not cast(w,2,Vector2(40,0)) and w.mana==460,"cooldown blocks repeated cast")
	w = fresh()
	var near = w.add_unit("melee",1,Vector2(3,0))
	var other = w.add_unit("siege",1,Vector2(0,6))
	w.locked = other
	check(cast(w,4,Vector2.ZERO) and w.arsenal.zones[0].p==other.p,"auto Horn prefers lock")
	w.arsenal.step(w,0.6)
	check(other.hp==0 and near.hp==near.max_hp,"Horn radius and delay")
	w = fresh()
	w.aim.auto_target = false
	check(cast(w,4,Vector2(0,-92)) and w.arsenal.zones[0].p==Vector2(0,-8),"manual Horn direction")
	w.hero.p = Vector2(8,2)
	check(not cast(w,1,Vector2(0,37)),"trap rejected in wall")
	check(cast(w,3,Vector2(0,92)),"dash starts")
	var end: Vector2 = w.arsenal.dash.goal
	w.arsenal.step(w,0.21)
	check(w.hero.p.y<3.7 and w.hero.p.y>3.4 and w.hero.p.is_equal_approx(end),"dash stops before wall at preview")
	w = fresh()
	w.hero.p = Vector2(15,0)
	check(cast(w,3,Vector2(92,0)),"dash toward tower")
	w.arsenal.step(w,0.21)
	check(w.hero.p.x<16.55 and w.hero.p.x>16.3,"tower blocks dash")
	w = fresh()
	var enemy = w.add_unit("siege",1,Vector2(5,0))
	check(cast(w,1,Vector2.ZERO) and w.arsenal.traps[0].p==enemy.p,"trap auto-target")
	w.arsenal.step(w,0.05)
	check(enemy.hp==280 and enemy.stun>0,"trap triggered and immobilised enemy")

func test_armies() -> void:
	var w = fresh()
	w.hero.p = Vector2(14,0)
	var tower = w.towers[4]
	var soldier = w.add_unit("melee",0,Vector2(13,0))
	w.tower_step(tower)
	check(soldier.hp==255 and w.hero.hp==1200 and w.threat==tower,"tower warning and minion priority")
	w.tower_step(tower)
	check(soldier.hp==255,"tower cooldown")
	soldier.hp = 0
	tower.cd = 0
	w.tower_step(tower)
	check(w.hero.hp==1045,"tower attacks hero")
	w.hurt(tower,2200,w.hero)
	w.step(0.01,Vector2.ZERO)
	check(not w.units.has(tower) and not w.field.blocked(tower.p,w.units,0.4),"destroyed tower removed and passable")
	w = fresh()
	w.rules.first_wave = 0.1
	w.rules.wave_seconds = 8.0
	w.wave_in = w.rules.first_wave
	w.step(0.11,Vector2.ZERO)
	var troops := []
	var slots := {}
	for u in w.units:
		if u.minion:
			troops.append(u)
			slots[u.p] = true
	check(w.wave==1 and w.wave_in==8 and troops.size()==24 and slots.size()==24,"configured wave, six distinct formations")
	check(troops[0].kind=="melee" and troops[2].kind=="ranged" and troops[3].kind=="siege","three minion classes")
	var start: Vector2 = troops[0].p
	for i in 60:
		w.step(1.0/60,Vector2.ZERO)
	check(troops[0].p.y<start.y-1 and troops[4].p.x>-28 and troops[8].p.y>0,"top mid bottom paths")
	var red = troops[12]
	red.p = Vector2(1,0)
	w.hurt(red,50,w.hero)
	w.soldier(red,0.05)
	check(w.hero.hp<1200,"minion retaliates")
	var siege = troops[3]
	siege.p = Vector2(19,-22)
	w.soldier(siege,0.05)
	check(w.towers[3].hp<2100,"siege damages opposing tower")
	var melee = troops[0]
	melee.p = Vector2.ZERO
	w.soldier(melee,0.05)
	check(red.hp<360,"minion attacks minion")
	w.hurt(red,9999,w.hero)
	w.step(0.05,Vector2.ZERO)
	check(not w.units.has(red),"dead minion removed")
	w = fresh()
	w.hero.p = Vector2(-32,0)
	for i in 450:
		w.step(0.05,Vector2.ZERO)
	check(w.wave==2 and w.sequence>=63,"second natural wave")
	var valid := true
	for u in w.units:
		if u.minion:
			valid = valid and w.field.inside(u.p) and not w.field.blocked(u.p,w.units,u.radius)
	check(valid,"lane units remain on traversable ground")

func test_routes() -> void:
	var w = fresh()
	w.hero.p = Vector2(0,25)
	w.spawn_wave()
	for i in 345:
		w.step(0.05,Vector2.ZERO)
	var lanes := {}
	var clear := true
	for u in w.units:
		if u.minion:
			lanes[u.lane+u.team*3] = true
			clear = clear and absf(u.p.x)<10
	check(clear and lanes.size()==6,"both armies pass friendly towers on all three lanes")
	w = Battle.new()
	w.start(true)
	var goals = [Vector2(-26,2),Vector2(16,2),Vector2(30,0)]
	var index := 0
	for frame in 1800:
		var drift := Vector2.ZERO
		if index<goals.size():
			if w.hero.p.distance_to(goals[index])<0.2:
				index+=1
			else:
				drift = w.hero.p.direction_to(goals[index])
		w.step(1.0/30,drift)
		if w.can_act():
			if w.hero.p.distance_to(w.cores[1].p)<=8:
				w.locked = w.cores[1]
			w.basic()
			for n in [2,4,1]:
				cast(w,n,Vector2.ZERO)
		if w.ended:
			break
	check(w.won and w.cores[1].hp==0,"spawn to victory via steering and legal attacks (%.2fs)"%w.age)
	w = fresh()
	w.hurt(w.hero,1500,w.towers[4])
	check(not w.can_act() and w.respawn>0,"dead hero locked")
	for i in 125:
		w.step(0.05,Vector2.ZERO)
	check(w.hero.hp==w.hero.max_hp and w.spawn_left>0 and w.hero.p==w.field.SPAWN,"respawn protected at home")
	w.step(1.6,Vector2.ZERO)
	check(w.can_act(),"control restored after respawn")
	w.hero.p = w.field.bushes[0]
	w.step(0.02,Vector2.ZERO)
	check(w.concealed and not w.hero_visible(),"bush hides idle hero from retaliation")
	check(cast(w,2,Vector2.LEFT*50) and w.hero_visible(),"casting breaks concealment")

func test_jungle() -> void:
	var w = fresh()
	var c = w.camps[0]
	w.jungle(c,0.1)
	check(c.timer>0 and c.mob.is_empty(),"spawn warning before camp")
	c.timer = 0
	w.jungle(c,0.01)
	w.hero.p = c.p+Vector2.RIGHT
	w.jungle(c,0.1)
	check(c.wind>0 and w.hero.hp==1200,"telegraph before damage")
	w.hero.p = c.p+Vector2.RIGHT*4
	w.jungle(c,0.7)
	check(w.hero.hp==1200,"escape avoids damage")
	c.mob.cd = 0
	w.hero.p = c.p+Vector2.RIGHT
	w.jungle(c,0.1)
	w.jungle(c,0.7)
	check(w.hero.hp<1200 and w.mana<500,"wild damage and mana loss")
	c.mob.hp = 10
	c.mob.p += Vector2.RIGHT
	w.hero.p = Vector2.ZERO
	w.jungle(c,4)
	check(c.mob.hp==c.mob.max_hp and c.mob.p==c.p,"leash reset and heal")
	w.hurt(c.mob,9999,w.hero)
	w.jungle(c,0.1)
	check(c.mob.is_empty() and c.timer==w.rules.camp_seconds,"dead camp timer")
	w.jungle(c,27)
	check(not c.mob.is_empty() and c.mob.hp==c.mob.max_hp,"camp respawn")
	w.objective.timer = 0
	w.jungle(w.objective,0.1)
	w.hurt(w.objective.mob,9999,w.hero)
	check(w.buff==w.rules.buff_seconds,"guardian grants temporary buff")
	w.buff = 0.01
	w.step(0.02,Vector2.ZERO)
	check(w.buff==0,"buff expiry")

func touch(p: Vector2,down: bool,id := 1) -> void:
	var e := InputEventScreenTouch.new()
	e.index = id
	e.pressed = down
	e.position = p
	root.push_input(e,true)

func drag(p: Vector2,id := 1) -> void:
	var e := InputEventScreenDrag.new()
	e.index = id
	e.position = p
	root.push_input(e,true)

func key(code: int,down: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = down
	root.push_input(e,true)

func mouse(p: Vector2,down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = p
	e.pressed = down
	root.push_input(e,true)

func frames(n := 4) -> void:
	for i in n:
		await process_frame

func test_scene() -> void:
	root.size = Vector2i(1280,720)
	root.content_scale_size = Vector2i(1280,720)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	change_scene_to_file("res://e11/select.tscn")
	await scene_changed
	await frames()
	print("selection viewport ",current_scene.size)
	touch(Vector2(865,320),true)
	touch(Vector2(865,320),false)
	touch(Vector2(640,610),true)
	touch(Vector2(640,610),false)
	await frames(6)
	var s = current_scene
	check(s.jester and s.actors.marisa.skeleton.get_bone_count()>0,"touch select Marisa and rig loaded")
	s.set_physics_process(false)
	var w = s.sim
	var p: Vector2 = w.hero.p
	w.hurt(w.hero,500,w.towers[4])
	w.step(0.1,Vector2.RIGHT)
	check(w.hero.hp==1200 and w.hero.p==p and not cast(w,1,Vector2(50,0)),"protected spawn locks move and cast")
	w.spawn_left = 0
	var q: Vector2 = s.ui.button(1)
	var joy: Vector2 = s.ui.joy()
	touch(joy,true,2)
	drag(joy+Vector2.RIGHT*55,2)
	touch(q,true)
	drag(q+Vector2(46,0))
	check(s.pad.axis().x>0.7 and w.aim.valid and w.arsenal.traps.is_empty(),"multitouch hold preview while moving")
	touch(q+Vector2(46,0),false)
	touch(joy,false,2)
	check(w.arsenal.traps[0].p.is_equal_approx(p+Vector2(3.75,0)),"release trap at chosen point")
	var e: Vector2 = s.ui.button(2)
	touch(e,true)
	drag(e+Vector2(-180,0))
	touch(e+Vector2(-180,0),false)
	check(w.aim.slot==-1 and w.arsenal.shots.is_empty(),"swipe out cancels")
	touch(e,true)
	drag(e+Vector2(60,0))
	key(KEY_ESCAPE,true)
	touch(e,false)
	check(w.arsenal.shots.is_empty(),"escape cancels")
	mouse(e,true)
	mouse(e+Vector2.RIGHT*80,false)
	check(w.arsenal.shots.size()==1,"desktop mouse cast")
	key(KEY_D,true)
	check(s.pad.axis()==Vector2.RIGHT,"keyboard movement")
	key(KEY_D,false)
	key(KEY_T,true)
	key(KEY_T,false)
	key(KEY_F,true)
	var motion := InputEventMouseMotion.new()
	motion.position = s.ui.project(p+Vector2.RIGHT*3,0)
	root.push_input(motion,true)
	key(KEY_F,false)
	check(not w.aim.auto_target and not w.arsenal.dash.is_empty(),"keyboard and cursor manual dash")
	s.zoom_by(100)
	check(s.camera.preferred==29,"maximum zoom")
	s.zoom_by(-100)
	check(s.camera.preferred==14,"minimum zoom")
	w.spawn_wave()
	w.finished.connect(func(_won,_p): finishes+=1)
	w.hurt(w.cores[1],9999,w.hero)
	w.hurt(w.cores[0],9999,w.hero)
	var old: float = w.age
	w.step(1,Vector2.RIGHT)
	check(w.ended and w.won and finishes==1 and w.age==old and s.chunks.size()==20,"victory once amid wave, dash and projectile")
	key(KEY_G,true)
	await frames()
	check(current_scene==s,"cinematic locks input")
	s.finale = 2
	touch(s.ui.result_button(true).get_center(),true)
	await frames(6)
	check(current_scene.jester and not current_scene.sim.ended and current_scene.sim.cores[1].hp==4200,"restart clean match")
	s = current_scene
	s.sim.hurt(s.sim.cores[0],9999,s.sim.towers[4])
	check(s.sim.ended and not s.sim.won,"defeat")
	s.finale = 2
	touch(s.ui.result_button(false).get_center(),true)
	await frames(6)
	check(current_scene.name=="HeroSelect","Hero Select return")
	key(KEY_ENTER,true)
	await frames(6)
	s = current_scene
	check(not s.jester and s.actors.hana.actor.mesh!=null and s.actors.hana.actor.is_visible_in_tree(),"Hana admitted with original shader")
	s.sim.spawn_left = 0
	s.sim.hero.hp = 100
	check(cast(s.sim,3,Vector2.ZERO) and s.sim.hero.hp==410,"Hana Restore")
	key(KEY_TAB,true)
	await frames(6)
	check(current_scene.name=="HeroSelect","Hana to selection without crash")

func run() -> void:
	test_casts()
	test_armies()
	test_jungle()
	test_routes()
	await test_scene()
	print("E11 checks=",total," failures=",failures)
	quit(int(total!=67 or not failures.is_empty()))

extends SceneTree
## Drive the actual select and match scenes with viewport events. Physics is
## stepped explicitly after scene changes so the same assertions work on APK data.
const Words = preload("res://e12/ui/locale.gd")
const Terrain = preload("res://e12/terrain.gd")
const DT = 1.0/60.0
var failures := []
var total := 0
var finishes := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, description: String) -> void:
	total += 1
	print("PASS " if ok else "FAIL ",description)
	if not ok:
		failures.append(description)

func frames(n := 3) -> void:
	for i in n:
		await process_frame

func touch(at: Vector2, pressed: bool, id := 1, cancel := false) -> void:
	var e := InputEventScreenTouch.new()
	e.index = id
	e.position = at
	e.pressed = pressed
	e.canceled = cancel
	root.push_input(e,true)

func drag(at: Vector2, id := 1) -> void:
	var e := InputEventScreenDrag.new()
	e.index = id
	e.position = at
	root.push_input(e,true)

func tap(at: Vector2) -> void:
	touch(at,true)
	touch(at,false)

func swipe(at: Vector2, motion: Vector2) -> void:
	touch(at,true)
	drag(at+motion)
	touch(at+motion,false)

func key(code: int, pressed := true) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = pressed
	root.push_input(e,true)

func mouse(at: Vector2, pressed: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = at
	e.pressed = pressed
	root.push_input(e,true)

func advance(s, n: int) -> void:
	for i in n:
		s._physics_process(DT)

func select_marisa() -> void:
	change_scene_to_file("res://e12/select.tscn")
	await scene_changed
	await frames()
	var menu = current_scene
	check(menu.name=="HeroSelect" and menu.previews.size()==2,"Hero Select has both previews")
	check(menu.txt("select")=="Pilih Hero" and Words.language==0,"BM default")
	tap(menu.LANG.get_center())
	check(menu.txt("select")=="Choose a Hero" and menu.txt("won")=="Victory","touch switches to EN")
	tap(menu.LANG.get_center())
	check(menu.txt("select")=="ヒーロー選択" and menu.txt("lost")=="敗北","touch switches to JA")
	tap(menu.HELP.get_center())
	await frames()
	check(menu.help and menu.txt("controls")=="操作方法","Japanese controls open")
	tap(menu.BACK.get_center())
	tap(menu.card(1).get_center())
	check(not menu.help and menu.picked==1,"touch selects Marisa")
	tap(menu.START.get_center())
	await frames(6)
	var s = current_scene
	s.set_physics_process(false)
	check(s.jester and s.actors.marisa.skeleton.get_bone_count()>0,"Marisa rig loaded")
	check(s.ui.txt("marisa")=="マリサ" and s.ui.txt("hit")=="命中","JA retained in match")
	key(KEY_L)
	key(KEY_L,false)
	check(s.ui.txt("wave")=="Gelombang","in-match language wraps back to BM")

func spawn_hero(s) -> void:
	var w = s.sim
	var p: Vector2 = w.hero.p
	var style := 1 if s.jester else 0
	var stage = s.stage
	var start_scale: float = s.actors.model.scale.x
	var start_y: float = s.actors.model.position.y
	check(stage.visible and stage.brush.get_shader_parameter("style")==style and
		stage.sparks.writing and stage.bloom.writing and not stage.shards.visible,
		"hero-specific arrival and particle layers for "+s.ui.hero_name)
	w.hurt(w.hero,500,w.towers[4])
	key(KEY_D)
	swipe(s.ui.button(1),Vector2.RIGHT*50)
	advance(s,35)
	key(KEY_D,false)
	await frames()
	check(w.spawn_left>0 and w.hero.hp==w.hero.max_hp and w.hero.p==p and
		w.aim.remaining[1]==0 and w.mana==500,"spawn protects HP, motion and skill input")
	check(s.actors.model.scale.x>start_scale and s.actors.model.position.y<start_y,
		"hero descends and scales into view")
	advance(s,65)
	await frames()
	check(w.can_act() and not stage.visible and s.actors.model.visible and
		s.actors.model.position.y>Terrain.height(p),"arrival clears and hero is grounded")

func test_input(s) -> void:
	var w = s.sim
	var q: Vector2 = s.ui.button(1)
	var e: Vector2 = s.ui.button(2)
	var joy: Vector2 = s.ui.joy()
	var p: Vector2 = w.hero.p
	touch(joy,true,2)
	drag(joy+Vector2.RIGHT*55,2)
	touch(q,true)
	drag(q+Vector2(46,0))
	advance(s,6)
	await frames()
	check(s.pad.axis().x>0.7 and w.hero.p.x>p.x and w.aim.valid and w.aim.owner==1 and
		w.arsenal.traps.is_empty(),"joystick moves while second finger holds trap preview")
	var goal: Vector2 = w.hero.p+Vector2(3.75,0)
	touch(joy,false,2)
	check(s.pad.axis()==Vector2.ZERO and w.aim.slot==1,"releasing joystick preserves aim")
	touch(q+Vector2(46,0),false)
	await frames()
	check(w.arsenal.traps.size()==1 and w.arsenal.traps[0].p.is_equal_approx(goal) and
		s.effects.crowns[0].visible,"release places one crown at preview")
	swipe(q,Vector2(65,0))
	check(w.aim.remaining[1]>0 and w.arsenal.traps.size()==1 and s.ui.outcome=="blocked",
		"cooldown blocks repeated cast")
	swipe(e,Vector2(-180,0))
	check(w.aim.slot==-1 and w.arsenal.shots.is_empty() and s.ui.outcome=="cancelled",
		"swipe outside cancel radius")
	touch(e,true)
	drag(e+Vector2(60,0))
	touch(e,false,1,true)
	check(w.aim.slot==-1 and w.aim.remaining[2]==0 and w.mana==500,"OS cancelled touch costs nothing")
	touch(e,true)
	drag(e+Vector2(60,0))
	key(KEY_ESCAPE)
	key(KEY_ESCAPE,false)
	touch(e,false)
	check(w.arsenal.shots.is_empty() and w.mana==500,"escape cancels held cast")
	var enemy = w.add_unit("siege",1,goal)
	advance(s,1)
	await frames()
	check(enemy.hp==280 and s.ui.outcome=="hit" and s.ui.response=="Q" and
		not s.effects.crowns[0].visible,"trap hit reaches HUD and removes crown")
	tap(s.ui.project(goal,1.0))
	touch(s.ui.button(0),true)
	check(w.locked==enemy and s.pad.basic_held and w.arsenal.shots.size()==1 and
		w.arsenal.shots[0].lock==enemy,"tap locks enemy and attack tracks target")
	advance(s,59)
	touch(s.ui.button(0),false)
	check(enemy.hp==100 and not s.pad.basic_held,"held attack repeats after cooldown")
	tap(s.ui.project(w.hero.p+Vector2.UP*3))
	check(w.locked.is_empty(),"tap empty ground unlocks")
	mouse(e,true)
	mouse(e+Vector2.UP*80,false)
	check(w.arsenal.shots.size()==1 and w.arsenal.shots[0].code=="E","desktop mouse launches dynamite")
	advance(s,30)
	await frames()
	check(s.ui.outcome=="miss" and s.ui.response=="E" and w.arsenal.shots.is_empty(),
		"empty impact reports a miss")
	var actor = s.actors.actors[enemy.id]
	w.hurt(enemy,999,w.hero)
	advance(s,1)
	check(not actor.visible and not s.actors.actors.has(enemy.id),"dead actor deactivated")
	var next = w.add_unit("siege",1,goal)
	check(s.actors.actors[next.id]==actor and actor.visible and next.hp==next.max_hp,
		"next siege reuses pooled actor with full life")

func test_camera(s) -> void:
	var cam = s.camera
	var w = s.sim
	tap(s.ui.tool(2).get_center())
	check(cam.preferred==20,"touch zoom out")
	tap(s.ui.tool(3).get_center())
	check(cam.preferred==18,"touch zoom in")
	var error := 0.0
	var clear := true
	for direction in [1,-1]:
		s.zoom_by(100*direction)
		var limit: float = cam.MAX_SIZE if direction>0 else cam.MIN_SIZE
		check(cam.preferred==limit,"zoom clamped to "+str(limit))
		for p in [Vector2(-32,0),Vector2(0,0),Vector2(0,7),Vector2(14,10),Vector2(45,30)]:
			cam.follow(p,3.0,false)
			for height in [0.0,3.1,5.8]:
				var pos := Vector3(p.x,Terrain.height(p)+height,p.y)
				clear = clear and cam.is_position_in_frustum(pos)
			for offset in [Vector2.ZERO,Vector2(2,1.1),Vector2(-3.3,-3.4),Vector2(0,3.5),Vector2(0,-3.25)]:
				var at: Vector2 = p+offset
				if w.field.inside(at):
					var screen: Vector2 = s.ui.project(at,0)
					error = maxf(error,s.ground(screen).distance_to(at))
	check(clear,"hero and structure heights in frustum at both zoom limits")
	print("Maximum sampled terrain round-trip error (m) ",error)
	check(error<0.01,"ground cursor matches river, banks, lanes and bases within 1 cm")
	w.hero.p = Vector2(8,2)
	cam.follow(w.hero.p,2.0,false)
	tap(s.ui.tool(1).get_center())
	key(KEY_F)
	var motion := InputEventMouseMotion.new()
	motion.position = s.ui.project(Vector2(8,5),0)
	root.push_input(motion,true)
	s._process(0.5)
	var preview: Vector2 = w.hero.p+w.aim.offset
	check(not w.aim.auto_target and w.aim.valid and cam.size>21 and preview.y<3.7,
		"manual keyboard cursor previews clipped dash and camera widens")
	key(KEY_F,false)
	advance(s,13)
	check(w.hero.p.is_equal_approx(preview) and not w.field.blocked(w.hero.p,w.structures,w.hero.radius),
		"dash stops at preview without wall clipping")

func test_armies(s) -> void:
	var w = s.sim
	var troop_count := 0
	var meshes := {}
	var lanes := {}
	var wild := {}
	var anchored := true
	await frames()
	for u in w.units:
		if u.kind=="hero":
			continue
		var a = s.actors.actors[u.id]
		anchored = anchored and a.visible and a.hp_anchor.global_position.y>a.position.y and a.origin!=null
		if u.minion and u.has("route"):
			troop_count += 1
			lanes[u.team*3+u.lane] = true
			meshes[u.kind] = a.body.mesh
		if u.team==2:
			wild[u.kind] = a.body.mesh
	check(troop_count==24 and lanes.size()==6,"first wave populates all six lane formations")
	check(meshes.size()==3 and meshes.melee!=meshes.ranged and meshes.siege!=meshes.ranged and
		meshes.melee!=meshes.siege,"melee, ranged and siege have distinct meshes")
	check(wild.size()==3 and wild.wisp!=wild.elite and wild.elite!=wild.guardian and
		wild.wisp!=wild.guardian,"wisp, elite and guardian have distinct meshes")
	check(anchored,"living units have visible actors, overhead anchors and projectile origins")
	var tower = w.towers[4]
	var building = s.actors.actors[tower.id]
	w.hero.p = Vector2(14,0)
	s.camera.follow(w.hero.p,1.0,false)
	advance(s,7)
	await frames()
	check(w.threat==tower and tower.windup>0 and building.gem.scale.x>1,
		"enemy tower threat and charging crystal")
	advance(s,6)
	check(w.hero.hp<w.hero.max_hp and tower.strike>0,"tower hit follows charge")
	w.hurt(tower,1300,w.hero)
	await frames()
	check(building.fracture.visible,"damaged tower shows fractures")
	w.hurt(tower,9999,w.hero)
	advance(s,1)
	check(not building.visible and not s.actors.actors.has(tower.id) and
		not w.field.blocked(tower.p,w.structures,0.46),"destroyed tower hidden and passable")
	var camp = w.objective
	w.hero.p = camp.p+Vector2.DOWN*2
	s.camera.follow(w.hero.p,1.0,false)
	advance(s,15)
	await frames()
	check(w.danger==camp.mob and camp.mob.windup>0 and camp.wind>0,
		"guardian telegraph is active before attack")
	var hp: float = w.hero.hp
	advance(s,25)
	check(w.hero.hp<hp and w.mana<500,"guardian strike costs health and mana")
	swipe(s.ui.button(4),Vector2.UP*23)
	advance(s,19)
	await frames()
	check(s.effects.giant.visible and w.arsenal.zones.size()==1 and
		s.camera.focus.y<w.hero.p.y,"Horn camera leads toward delayed landing")
	advance(s,14)
	check(s.hitstop>0 and s.recoil>0 and camp.mob.air>0 and s.ui.response=="R" and
		s.ui.outcome=="hit","Horn hit applies hitstop, recoil, airborne and HUD confirmation")
	var stamp: float = w.age
	advance(s,1)
	check(w.age==stamp,"simulation pauses during hitstop")
	advance(s,30)
	await frames()
	var beast = s.actors.actors[camp.mob.id]
	check(beast.position.y>Terrain.height(camp.mob.p)+0.8 and w.arsenal.in_zone(camp.mob.p),
		"airborne guardian above Carnival zone")
	w.hurt(w.hero,9999,camp.mob)
	advance(s,75)
	await frames()
	check(not w.can_act() and not s.actors.model.visible and w.respawn>0,"fallen hero hidden until respawn")
	advance(s,290)
	await frames()
	check(s.stage.visible and w.spawn_left>0 and w.hero.p==w.field.SPAWN and
		w.hero.hp==w.hero.max_hp and s.camera.focus==w.hero.p,"respawn replays arrival with camera reset")
	advance(s,100)

func test_endings(s) -> void:
	var w = s.sim
	advance(s,ceili(w.aim.remaining[3]/DT)+1)
	w.hero.p = Vector2(30,1)
	s.camera.follow(w.hero.p,2.0,false)
	swipe(s.ui.button(1),Vector2.UP*55)
	swipe(s.ui.button(2),Vector2.RIGHT*65)
	swipe(s.ui.button(3),Vector2.LEFT*60)
	await frames()
	check(w.wave>0 and w.units.any(func(u): return u.minion) and not w.arsenal.shots.is_empty()
		and not w.arsenal.traps.is_empty() and not w.arsenal.dash.is_empty() and s.effects.echo.visible,
		"minions, trap, projectile, dash and mirror live before base destruction")
	w.finished.connect(func(_won,_p): finishes+=1)
	w.hurt(w.cores[1],9999,w.hero)
	w.hurt(w.cores[0],9999,w.hero)
	var stamp: float = w.age
	w.step(1.0,Vector2.RIGHT)
	check(w.ended and w.won and finishes==1 and w.age==stamp and not s.effects.visible,
		"one victory freezes simulation and clears combat effects")
	key(KEY_G)
	key(KEY_G,false)
	tap(s.ui.result_button(false).get_center())
	await frames(15)
	var core = s.actors.actors[w.cores[1].id]
	check(current_scene==s and not s.changing and core.fracture.visible and not s.stage.shards.visible,
		"fracture anticipation locks keyboard and touch navigation")
	await frames(40)
	check(s.stage.shards.is_visible_in_tree() and s.stage.shards.multimesh.instance_count==42
		and not core.visible and s.camera.focus.distance_to(w.cores[1].p)<0.05,
		"Crimson core replaced by 42 instanced shards in camera focus")
	await frames(90)
	check(s.finale>1.85 and not s.stage.visible and s.ui.txt("won")=="Kemenangan",
		"victory panel outlasts shatter effect")
	tap(s.ui.result_button(true).get_center())
	await frames(6)
	s = current_scene
	w = s.sim
	check(s.jester and not w.ended and w.cores[1].hp==4200 and w.wave==0 and w.mana==500
		and w.arsenal.echo.is_empty() and w.arsenal.traps.is_empty(),"restart resets Marisa match state")
	w.hurt(w.cores[0],9999,w.towers[4])
	await frames(55)
	check(w.ended and not w.won and s.final_point==w.cores[0].p and s.stage.shards.is_visible_in_tree(),
		"defeat shatters the Azure base even during spawn")
	await frames(62)
	tap(s.ui.result_button(false).get_center())
	await frames(6)
	check(current_scene.name=="HeroSelect","defeat panel returns to Hero Select")

func test_hana() -> void:
	var menu = current_scene
	tap(menu.card(0).get_center())
	tap(menu.START.get_center())
	await frames(6)
	var s = current_scene
	s.set_physics_process(false)
	var w = s.sim
	check(not s.jester and s.actors.hana.actor.mesh!=null and s.actors.hana.actor.is_visible_in_tree()
		and w.aim.specs.size()==4,"Hana mesh loads with original three-skill kit")
	await spawn_hero(s)
	w.hero.hp = 100
	tap(s.ui.button(3))
	check(w.hero.hp==410 and s.ui.response=="H" and w.aim.remaining[3]>0,"Hana Restore touch")
	swipe(s.ui.button(1),Vector2.RIGHT*61)
	check(w.arsenal.shots.size()==1 and w.arsenal.shots[0].code=="P","Hana Pulse projectile")
	var p: Vector2 = w.hero.p
	swipe(s.ui.button(2),Vector2.RIGHT*92)
	advance(s,13)
	await frames()
	check(w.hero.p.distance_to(p)>3.7 and w.arsenal.echo.is_empty(),"Hana Step lands without mirror")
	tap(s.ui.tool(0).get_center())
	await frames(6)
	check(current_scene.name=="HeroSelect","match menu returns Hana to selection")

func run() -> void:
	root.size = Vector2i(1280,720)
	root.content_scale_size = root.size
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	await select_marisa()
	await spawn_hero(current_scene)
	await test_input(current_scene)
	test_camera(current_scene)
	await test_armies(current_scene)
	await test_endings(current_scene)
	await test_hana()
	print("E12 scene checks=",total," failures=",failures)
	quit(int(total!=69 or not failures.is_empty()))

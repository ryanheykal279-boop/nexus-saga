extends SceneTree
## End-to-end roster checks in the shipping scene, without a second courtyard.
var failures: Array[String] = []
var checks := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, title: String) -> void:
	checks += 1
	if not ok:
		failures.append(title)
		push_error(title)

func key(code: int, held: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = held
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func tap(code: int) -> void:
	key(code, true)
	key(code, false)

func touch(pos: Vector2, down: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = 4
	event.position = pos
	event.pressed = down
	root.push_input(event, true)

func frames(n := 5) -> void:
	for i in n:
		await physics_frame

func check_arena(arena: Node) -> void:
	check(arena.scene_file_path == "res://game/arena/training.tscn", "training scene")
	check(arena.camera == root.get_camera_3d(), "active camera")
	check(arena.visuals.get_children().filter(func(n): return n.scene_file_path == "res://assets/models/courtyard.glb").size() == 1, "one courtyard")
	check(current_scene.find_children("*", "StaticBody3D", true, false).size() >= 1, "court collision")
	var q := PhysicsRayQueryParameters3D.create(arena.hero.position + Vector3.UP * 0.34,arena.hero.position - Vector3.UP * 0.1)
	check(not arena.get_world_3d().direct_space_state.intersect_ray(q).is_empty(), "spawn floor ray")
	for i in [1, 2, 0]:
		tap(KEY_1+i)
		await frames(3)
		check(is_equal_approx(arena.camera.size, [14.1,7.9,3.9][i]), "camera "+str(i))
		check(arena.camera.is_position_in_frustum(arena.hero.position+Vector3.UP), "frustum "+str(i))

func test_hana() -> void:
	var match_node := current_scene
	check(match_node.name == "HanaMatch", "Hana selected")
	var a = match_node.arena
	await check_arena(a)
	var body = match_node.hana.actor
	check(body.is_visible_in_tree() and not match_node.spirit.visible, "Hana visible")
	check(match_node.hana.bank.attempts == 3, "3 Hana LODs admitted")
	for level in 3:
		check(match_node.hana.control.manual(level), "LOD "+str(level))
		for uniform in ["face","cloth","palette"]:
			check(body.material_override.get_shader_parameter(uniform) is Texture2D, "Hana "+uniform)
		check(body.mesh.get_surface_count()==1 and body.material_override.get_shader_parameter("combat")==1.0, "masked material")
	var player: AnimationPlayer = a.visuals.animators[a.hero]
	check(player.current_animation=="Idle", "SpiritRig idle")
	check(not match_node.has_node("Marisa"), "no Marisa input")
	var pos: Vector3 = a.hero.position
	key(KEY_D,true)
	await frames(10)
	key(KEY_D,false)
	check(a.hero.position.distance_to(pos)>0.4 and player.current_animation=="Move", "Hana WASD")
	var joy: Vector2 = a.hud.controls.center() + Vector2(45,0)
	touch(joy,true)
	pos = a.hero.position
	await frames(5)
	touch(joy,false)
	check(a.hero.position.distance_to(pos)>0.06, "Hana stick")
	key(KEY_SPACE,true)
	await frames()
	key(KEY_SPACE,false)
	check(a.guardian.health<600 and player.current_animation=="Cast", "Hana strike")
	tap(KEY_Q)
	await frames()
	check(a.hero.remaining[1]>0 and a.guardian.health < 500, "Hana pulse")
	pos = a.hero.position
	tap(KEY_E)
	await frames()
	check(a.hero.position.distance_to(pos)>3.5, "Hana dash")
	a.hero.damage(130)
	tap(KEY_F)
	await frames()
	check(a.hero.health == a.hero.max_health, "Hana restore")
	tap(KEY_P)
	check(a.paused, "original pause")
	tap(KEY_P)
	tap(KEY_G)
	await frames(8)
	check(current_scene.arena.guardian.health==600 and current_scene.arena.clock<0.5, "Hana reset")
	tap(KEY_TAB)
	await frames(8)
	check(current_scene.name == "HeroSelect", "return to roster")

func test_marisa() -> void:
	check(current_scene.name == "MarisaMatch", "Marisa selected")
	var a = current_scene.arena
	var b = current_scene.bridge
	var g = b.game
	var h = b.hero
	await check_arena(a)
	check(not a.is_physics_processing() and not a.hud.is_visible_in_tree() and a.hud.process_mode==Node.PROCESS_MODE_DISABLED,"one controller")
	check(h.skeleton.get_bone_count()==53 and h.materials.size()==28 and h.state=="Idle","Marisa rig and idle")
	check(b.sound.voice_slots.size()==11 and b.sound.voice.stream==null, "no voice")
	for slot in b.sound.voice_slots.values():
		check(slot==null,"empty slot")
	check(b.sound.channels.size()==15,"15 SFX")
	var joy: Vector2 = b.get_node("HUD").pivot()+Vector2(24,0)
	var p: Vector2 = g.pos
	touch(joy,true)
	await frames(8)
	check(h.state=="Walk" and p.distance_to(g.pos)>0.1, "Marisa walk")
	touch(joy,false)
	key(KEY_D,true)
	await frames(6)
	check(h.state=="Run","Marisa run")
	key(KEY_D,false)
	await frames()
	check(h.state=="Idle" and absf(h.position.y)<0.18,"Marisa idle on floor")
	tap(KEY_SPACE)
	await frames(26)
	check(a.guardian.health==510 and g.guard.hits==1 and g.guard.last==90, "strike linked")
	tap(KEY_Q)
	tap(KEY_Q)
	await frames(22)
	check(g.guard.marks==1 and g.active(g.guard,"stun") and g.slow(g.guard)==0.4, "trap linked")
	check(g.cooldown("Q")>450 and g.mana==500 and a.hero.remaining[1]==0,"Q no Hana input")
	tap(KEY_E)
	await frames(40)
	check(g.guard.hp==110 and a.guardian.health==110 and g.guard.marks==2 and g.mana==460, "E damage")
	check(g.cooldown("E")>310 and a.hero.remaining[2]==0, "E no dash")
	p=g.pos
	tap(KEY_SHIFT)
	await frames(17)
	check(b.clone.visible and g.mana==400 and absf(p.distance_to(g.pos)-5.5)<0.01,"dash and clone")
	check(g.cooldown("F")>690, "feint cooldown")
	tap(KEY_G)
	await frames(8)
	b=current_scene.bridge
	g=b.game
	a=current_scene.arena
	check(g.mana==500 and g.enemies.size()==2 and g.mirror.is_empty() and g.ready_at.is_empty(), "reset")
	tap(KEY_T)
	tap(KEY_T)
	await frames()
	check(b.bots.size()==4 and g.enemies.size()==4, "two dummies")
	b.pinned=true
	b.point=Vector2(0.5,-0.4)
	tap(KEY_R)
	tap(KEY_R)
	await frames(20)
	check(g.mana==350 and b.hero.state=="SkillCast1" and g.pending.code=="R","windup")
	await frames(40)
	check(a.guardian.health==0 and a.respawning.has(a.guardian), "arena guardian defeated")
	check(not g.zone.is_empty() and g.cooldown("R")>2620 and b.used>0,"zone and cooldown")
	for d in g.enemies.slice(2):
		check(d.hp==2700 and d.hits==1 and d.marks==2, "900 once per dummy")
		check(g.active(d,"air") and g.active(d,"stun") and g.slow(d)==0.4 and g.speed_factor(d)==0.7,"ultimate status")
	for effect in ["horn","impact","zone","mark","stun"]:
		check(b.sound.history.any(func(row): return row[1]==effect), "audio "+effect)
	await frames(245)
	check(g.zone.is_empty() and g.guard.hp==600 and a.guardian.visible and a.guardian.health==600,"guardian revival and zone cleanup")
	tap(KEY_K)
	await frames(6)
	check(g.hp==0 and b.hero.state=="DeathFall" and a.respawning.has(a.hero), "Marisa defeated")
	await frames(242)
	check(g.hp==1200 and b.hero.state=="Idle" and a.hero.visible,"Marisa revived")
	check(g.cooldown("R")>0,"revival preserves remaining cooldown")
	tap(KEY_G)
	await frames(8)
	b=current_scene.bridge
	g=b.game
	a=current_scene.arena
	# Test the clone's timed explosion and two-mark root on a living dummy.
	tap(KEY_T)
	var bait: Dictionary = g.enemies[2]
	bait.p = g.pos + Vector2(1.3,0)
	g.mark(bait,2)
	tap(KEY_SHIFT)
	for i in 245:
		await physics_frame
		if g.mirror.is_empty():
			break
	check(g.active(bait,"root") and bait.hp==3300 and bait.marks==3,"clone burst and root")
	await frames(39)
	check(not g.active(bait,"root") and not b.clone.visible, "root expiry")
	tap(KEY_G)
	await frames(8)
	b=current_scene.bridge
	g=b.game
	a=current_scene.arena
	# Start a controlled objective trial inside strike range.
	g.pos=Vector2(8,0)
	b.place_hero()
	b.follow(1.0)
	var aim: Vector2 = b.camera.unproject_position(Vector3(13,0.06,0))
	touch(aim,true)
	touch(aim,false)
	check(b.pinned and b.point.distance_to(g.crystal.p)<0.6,"pin target by touch")
	tap(KEY_E)
	await frames(40)
	check(a.enemy_base.health==600 and a.winner==-1,"crystal HP")
	tap(KEY_R)
	await frames(59)
	print("Objective ",a.enemy_base.health, " outcome ",a.winner, " pin ",b.point," ",g.logbook.slice(0,6))
	check(a.winner==Fighter.Team.AZURE and a.enemy_base.health==0,"arena victory")
	tap(KEY_G)
	await frames(8)
	check(current_scene.arena.winner==-1 and current_scene.arena.enemy_base.health==1000, "winner reset")
	var nav = current_scene.get_children().filter(func(n): return n is CanvasLayer)[0]
	touch(nav.button.get_global_rect().get_center(),true)
	await frames(6)
	check(current_scene.name=="HeroSelect","touch return")

func run() -> void:
	root.size = Vector2i(1280,720)
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await frames(8)
	check(current_scene.name == "HeroSelect" and current_scene.previews.size()==2,"entry point")
	tap(KEY_ENTER)
	await frames(8)
	await test_hana()
	touch(Vector2(860,320),true)
	touch(Vector2(860,320),false)
	check(current_scene.picked == 1, "select Marisa by touch")
	touch(Vector2(640,617),true)
	touch(Vector2(640,617),false)
	await frames(8)
	await test_marisa()
	tap(KEY_1)
	tap(KEY_ENTER)
	await frames(8)
	check(current_scene.name=="HanaMatch" and not current_scene.has_node("Marisa"),"Hana again")
	print("E09 checks=",checks," failures=",failures)
	quit(int(not failures.is_empty()))

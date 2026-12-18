extends SceneTree
## Focused post-change check. Run at --fixed-fps 60 against source or --main-pack.
const Words := preload("res://e12/ui/locale.gd")
var failed := false

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	print("PASS " if ok else "FAIL ",label)
	failed = failed or not ok

func frames(count: int) -> void:
	for i in count:
		await process_frame

func touch(at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.pressed = pressed
	event.position = at
	root.push_input(event,true)

func drag(at: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.position = at
	root.push_input(event,true)

func tap(at: Vector2, offset := Vector2.ZERO) -> void:
	touch(at,true)
	if offset != Vector2.ZERO:
		drag(at+offset)
	touch(at+offset,false)

func geometry(model, glass: Material = null) -> Vector3i:
	# Ignore the selection ring. Count visible, skinned body geometry only.
	var counts := Vector3i.ZERO
	for part: MeshInstance3D in model.actor.find_children("*","MeshInstance3D",true,false):
		if not part.is_visible_in_tree() or not part.mesh is ArrayMesh or not part.skin or \
				part.get_node_or_null(part.skeleton)!=model.skeleton or part.material_override!=glass:
			return Vector3i.ZERO
		for i in part.mesh.get_surface_count():
			counts.x += 1
			counts.y += part.mesh.surface_get_array_len(i)
			counts.z += part.mesh.surface_get_array_index_len(i)
	return counts

func test_mirror(s, victim) -> void:
	var w = s.sim
	var origin: Vector2 = w.hero.p
	var hero = s.actors.marisa
	var clone = s.effects.echo
	var original := geometry(hero)
	check(not clone.is_visible_in_tree() and original.y>0,"Marisa loaded, mirror hidden before F")
	tap(s.ui.button(3),Vector2.RIGHT*92)
	await frames(16)
	check(w.arsenal.echo.get("hp")==300 and w.arsenal.echo.get("p")==origin and
			w.hero.p.distance_to(origin)>5.4 and Vector2(clone.position.x,clone.position.z)==origin,
			"F Mirror Feint dashes and leaves a 25% HP clone at the cast origin")
	var copy := geometry(clone,s.effects.glass)
	print("Visible skinned geometry (surfaces, vertices, indices) hero ",original," clone ",copy)
	check(clone.is_visible_in_tree() and clone.skeleton!=hero.skeleton and
			clone.player.is_playing() and clone.player.current_animation=="Idle" and
			copy.x>0 and copy.x<original.x and copy.y==original.y and copy.z==original.z and
			geometry(hero)==original,"Visible glass clone retains Marisa geometry on a separate animated rig")
	if w.arsenal.echo.is_empty():
		return
	# Deliver lethal damage through the same path used by enemy attacks.
	w.hurt(w.arsenal.echo,300,victim)
	await frames(4)
	check(w.arsenal.echo.is_empty() and not clone.is_visible_in_tree() and
			w.fx.any(func(e): return e.kind=="burst" and e.code=="F" and e.p==origin and e.r==3) and
			victim.hp==1000 and victim.marks==3 and victim.root>0 and w.slow(victim)==0.4,
			"Clone destruction hides the mesh and bursts for 300 damage, slow, root and third mark")

func test_skills(s) -> void:
	var w = s.sim
	var names := ["Basic Attack","Hidden Trap","Splitting Dynamite","Mirror Feint","Horn of Catastrophe"]
	check(w.aim.specs.map(func(x): return x.code)==["A","Q","E","F","R"] and
			w.aim.specs.map(func(x): return x.name)==names,"Marisa ability identities and slot order")
	var e: Vector2 = s.ui.button(2)
	touch(e,true)
	drag(e+Vector2.UP*48)
	check(w.aim.slot==2 and w.aim.valid and w.arsenal.shots.is_empty(),"E aims before release")
	touch(e+Vector2.LEFT*180,false)
	check(w.aim.slot==-1 and w.aim.remaining[2]==0 and w.mana==500 and s.ui.outcome=="cancelled",
			"Aim cancels beyond the ring without mana or cooldown")
	var cast := Vector2.UP*26
	tap(s.ui.button(1),cast)
	await frames(3)
	check(w.arsenal.traps.size()==1 and s.effects.crowns[0].is_visible_in_tree(),"Q Hidden Trap places a crown")
	# Stationary practice target inside both the crown and the future echo's blast.
	var victim = w.add_unit("guardian",2,w.hero.p+Vector2.UP*2)
	await frames(2)
	check(victim.hp==1700 and victim.stun>0 and victim.marks==1,"Trap applies stun and first mark")
	tap(e,cast)
	check(w.arsenal.shots.size()==1 and w.arsenal.shots[0].code=="E","E Splitting Dynamite launches")
	await frames(14)
	check(victim.hp==1300 and victim.marks==2 and w.arsenal.shots.is_empty(),"Dynamite applies second mark")
	await test_mirror(s,victim)
	var target = w.add_unit("guardian",2,w.hero.p+Vector2.RIGHT*4)
	tap(s.ui.button(4),Vector2.RIGHT*46)
	await frames(19)
	check(s.effects.horn.is_visible_in_tree() and s.effects.giant.is_visible_in_tree() and
			s.effects.words.size()==2 and s.effects.words.all(func(word): return word.is_visible_in_tree() and word.text=="HONK!") and
			target.hp==2000,"R Horn of Catastrophe shows horn, HONK calls and Fat Clown before impact")
	await frames(18)
	check(target.hp==1100 and target.air>0 and target.marks==2 and w.arsenal.in_zone(target.p) and
			s.ui.response=="R" and s.ui.outcome=="hit","Horn impact launches target and activates Carnival")

func run() -> void:
	root.size = Vector2i(1280,720)
	root.content_scale_size = root.size
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	await frames(3)
	var menu = current_scene
	check(menu.name=="HeroSelect" and menu.previews.size()==2,"Hero Select loads both previews")
	tap(menu.LANG.get_center())
	tap(menu.card(1).get_center())
	tap(menu.START.get_center())
	await scene_changed
	await frames(3)
	var s = current_scene
	var w = s.sim
	check(s.jester and Words.language==1 and w.spawn_left>0 and s.stage.visible,"Marisa spawn starts")
	await frames(98)
	var joy: Vector2 = s.ui.joy()
	touch(joy,true)
	drag(joy+Vector2.RIGHT*64)
	await frames(6)
	touch(joy,false)
	check(w.can_act() and w.hero.p.x>w.field.SPAWN.x and s.pad.axis()==Vector2.ZERO,
			"Joystick moves Marisa after arrival and releases")
	await test_skills(s)
	w.hurt(w.cores[1],9999,w.hero)
	check(w.ended and w.won and s.final_point==w.cores[1].p and not s.effects.visible,
			"Crimson core destruction ends combat and starts finale")
	await frames(55)
	check(s.stage.shards.is_visible_in_tree(),"Base shatters")
	await frames(70)
	check(s.finale>1.85 and s.ui.txt("won")=="Victory","Victory panel unlocked")
	tap(s.ui.result_button(true).get_center())
	await scene_changed
	await frames(3)
	s = current_scene
	check(s.jester and s.sim!=w and not s.sim.ended and s.sim.cores[1].hp==4200 and
			s.sim.arsenal.echo.is_empty() and not s.effects.echo.visible,"Restart resets Marisa and core")
	tap(s.ui.tool(0).get_center())
	await scene_changed
	tap(current_scene.card(0).get_center())
	tap(current_scene.START.get_center())
	await scene_changed
	await frames(3)
	s = current_scene
	check(not s.jester and s.actors.hana.actor.mesh!=null and s.actors.hana.actor.is_visible_in_tree()
			and s.sim.aim.specs.map(func(x): return x.code)==["A","P","S","H"] and s.effects.echo==null,
			"Hana loads with original Strike, Pulse, Step and Restore kit and no clone")
	unload_current_scene()
	await frames(3)
	print("E12 FINAL SMOKE FAIL" if failed else "E12 FINAL SMOKE PASS")
	quit(int(failed))

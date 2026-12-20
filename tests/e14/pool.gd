extends SceneTree
## Isolate storage lifetime, rendering streams and effects from map load times.
const Battle = preload("res://e12/battle.gd")
const Visuals = preload("res://e12/visuals.gd")
const Effects = preload("res://e12/effects.gd")
const Camera = preload("res://e12/camera.gd")
var checks := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, label: String) -> void:
	checks += 1
	if not condition:
		failures += 1
	print("PASS " if condition else "FAIL ", label)

func projectiles() -> void:
	var world := Battle.new()
	world.start(true)
	var ammo = world.arsenal
	world.hero.p = Vector2.ZERO
	var victim = world.add_unit("melee",1,Vector2.RIGHT)
	ammo.fire(world,world.aim.specs[0],victim.p,victim)
	var first: Dictionary = ammo.shots[0]
	ammo.step(world,0.1)
	check(ammo.shots.is_empty() and ammo._available.size()==1 and first.lock.is_empty(),
			"Basic attack releases target and returns a spent shot")
	ammo.fire(world,world.aim.specs[2],Vector2(4,2),victim)
	check(is_same(first,ammo.shots[0]) and first.code=="E" and first.p==Vector2.ZERO
		and first.goal==Vector2(4,2) and first.speed==15 and first.lock.is_empty(),
		"Reused Splitting Dynamite has the new path and no homing reference")
	for i in 20:
		ammo.fire(world,world.aim.specs[2],Vector2(-4,-2),victim)
	check(ammo.shots.size()==21 and not is_same(ammo.shots[0],ammo.shots[1]),
		"Active ordnance is independent above the free-list limit")
	ammo.step(world,1)
	check(ammo.shots.is_empty() and ammo._available.size()==ammo.STORED_SHOTS,
		"Retained projectile storage plateaus at capacity")
	var count: int = world.fx.size()
	world.step(0.5,Vector2.ZERO)
	check(world._effects.size()==count,"All expired flash records are recycled")

func squads(world,actors,cam) -> void:
	var lineup := []
	for i in 36:
		lineup.append(world.add_unit("melee",1,Vector2(i%9-4,floori(i/9.0)-2)))
	actors.sync(world,cam,0.01)
	var unit = actors.actors[lineup[0].id]
	var fx = actors.effects
	var active := 0
	var streams := 0
	for group in fx.groups:
		active += group.used
		if group.used>0: streams += 1
	check(active==128 and streams==3,"32 melee actors use three streams for 128 animated parts")
	check(not unit.meshes[0].visible and actors.actors[lineup[-1].id].meshes[0].visible,
		"Overflow actors keep their complete individual meshes")
	check(fx.contacts.multimesh.visible_instance_count>=36,"Ground contacts share one stream")
	lineup[0].hit = 1.0
	actors.sync(world,cam,0.01)
	check(unit.meshes[0].visible and unit.meshes[0].material_overlay==fx.flash,
		"Hit switches to the original overlay path")
	var recycled = actors.actors[lineup[1].id]
	recycled.strike_point = Vector3.ONE
	for u in lineup: actors.erase(u.id)
	check(not recycled._instanced and recycled.meshes[0].visible and not recycled.visible
		and recycled.strike_point==Vector3.ZERO and not unit.current_hit,
		"Pool entries restore mesh visibility and forget the last target and hit state")
	for u in lineup: world.units.erase(u)
	actors.sync(world,cam,0.01)
	check(fx.groups.all(func(group): return group.multimesh.visible_instance_count==0),
		"Unused streams have zero visible instances")
	var next = world.add_unit("melee",1,Vector2.ONE)
	var reused = actors.actors[next.id]
	next.hidden = true
	actors.sync(world,cam,0.01)
	check(not reused.visible and fx.groups.all(func(group): return group.used==0),
		"Hidden minion doesn't submit geometry from an earlier lifetime")
	next.hidden = false
	next.hit = 1.0
	actors.sync(world,cam,0.01)
	cam.arrive(Vector2(-35,0))
	actors.sync(world,cam,0.01)
	check(not reused.current_hit and not reused._instanced and reused.meshes[0].visible,
		"Off-screen fallback discards the hit overlay and keeps ordinary meshes")
	cam.arrive(Vector2.ZERO)
	next.hit = 0.0
	actors.sync(world,cam,0.01)
	check(actors.reserve[recycled.key].size()==35 and actors.actors[next.id]._instanced,
		"Minion presenter returned to a clean batch after pool reuse")
	check(fx.debris.size()==16,"Death debris has a fixed simultaneous cap")
	actors.sync(world,cam,1.0)
	check(fx.debris.is_empty() and fx._recycled.size()==16,"Retired debris storage is reusable")
	fx.disintegrate(Vector3.ZERO,0,1,"melee")
	check(fx._recycled.size()==15 and fx.debris.size()==1,"Debris takes a recycled record")

func particles(world,fx) -> void:
	var origin: Vector2 = world.hero.p
	world.arsenal.fire(world,world.aim.specs[3],origin+Vector2.RIGHT*3,{})
	fx.update(0.01)
	check(fx.echo.visible and fx.echo.process_mode==Node.PROCESS_MODE_INHERIT and fx.seal_count==1,
		"Live Mirror Feint retains the animated clone and seal")
	world.arsenal.pop_echo(world)
	fx.update(0.01)
	check(not fx.echo.visible and fx.echo.process_mode==Node.PROCESS_MODE_DISABLED,
		"Hidden clone stops processing after burst")
	world.arsenal.fire(world,world.aim.specs[1],origin+Vector2.RIGHT,{})
	world.arsenal.fire(world,world.aim.specs[4],origin-Vector2.RIGHT,{})
	world.arsenal.zones[0].delay=0.32
	fx.update(0.01)
	check(fx.horn.visible and fx.giant.visible and fx.crowns[0].visible,
		"Horn, giant and crown remain visible together")
	world.arsenal.zones[0].delay = 0.0
	world.arsenal.zones[0].time = 3.0
	world.fx.back().time=0.18
	var counts := []
	var prior: Mesh
	for tier in 4:
		fx.apply_quality(tier)
		fx.update(0.01)
		counts.append(fx.cut.submitted+fx.glow.submitted)
		check(fx.seal_count==3 and fx.crowns[0].visible and not fx.horn.visible,
			"Tier %d keeps trap, carnival and burst projections"%tier)
		var grid = fx.seals[1].mesh
		if prior:
			check(grid.surface_get_array_index_len(0)>prior.surface_get_array_index_len(0),
				"Changing to tier %d refreshes an already active projection"%tier)
		prior = grid
		fx.apply_quality(tier)
		fx.update(0.01)
		check(fx.seals[1].mesh==grid,"Tier %d reuses unchanged terrain projection"%tier)
	print("Submitted quads per tier ",counts)
	check(counts[3]>counts[2] and counts[2]>counts[1] and counts[1]>counts[0] and counts[0]>0,
		"Decorative density scales across all four tiers")

func run() -> void:
	projectiles()
	var world := Battle.new()
	var actors := Visuals.new()
	var cam := Camera.new()
	var fx := Effects.new()
	root.add_child(cam)
	root.add_child(actors)
	root.add_child(fx)
	actors.setup(true)
	world.created.connect(actors.create)
	world.removed.connect(actors.erase)
	world.start(true)
	cam.arrive(Vector2.ZERO)
	fx.setup({sim=world,camera=cam})
	squads(world,actors,cam)
	world.hero.p=Vector2.ZERO
	particles(world,fx)
	var clone := weakref(fx.echo) as WeakRef
	var group := weakref(actors.effects.groups[0]) as WeakRef
	fx.free()
	actors.free()
	cam.free()
	await process_frame
	check(clone.get_ref()==null and group.get_ref()==null,"Clone and pooled streams freed with scene")
	print("E14 POOL checks=%d failures=%d"%[checks,failures])
	quit(int(failures!=0))

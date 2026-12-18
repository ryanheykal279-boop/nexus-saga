extends SceneTree
## Create disposable PackedScenes in memory and exercise the public artist slots.
const Visuals = preload("res://e12/visuals.gd")
const Battle = preload("res://e12/battle.gd")
var failures := []
var total := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, description: String) -> void:
	total += 1
	print("PASS " if ok else "FAIL ",description)
	if not ok:
		failures.append(description)

func prefab(title: String, offset := Vector3.ZERO, with_hp := false) -> PackedScene:
	var node := Node3D.new()
	node.name = title
	node.position = offset
	if with_hp:
		var hp := Marker3D.new()
		hp.name = "HPAnchor"
		hp.position.y = 7
		node.add_child(hp)
		hp.owner = node
	var scene := PackedScene.new()
	if scene.pack(node)!=OK:
		push_error("Cannot pack "+title)
	node.free()
	return scene

func run() -> void:
	var actors := Visuals.new()
	var battle := Battle.new()
	root.add_child(actors)
	var chrome := StandardMaterial3D.new()
	actors.team_materials[1] = chrome
	for part in ["BaseMesh","Decor","TeamCrystal","Emitter","Fractures","DestructionVFX"]:
		actors.replacements["tower_0/"+part] = prefab("new_"+part)
	actors.replacements["tower_0/ProjectileOrigin"] = prefab("start",Vector3(0.5,0.25,0.5))
	actors.replacements["tower_0/HPAnchor"] = prefab("hp",Vector3.UP*0.25)
	actors.replacements["guardian_2"] = prefab("monster",Vector3.ZERO,true)
	actors.replacements["guardian_2/HPAnchor"] = prefab("unused",Vector3.UP*2)
	actors.replacements["ranged_1/Weapon"] = prefab("hand")
	actors.replacements["ranged_1/Boot-1"] = prefab("foot")
	actors.setup(true)
	battle.created.connect(actors.create)
	battle.removed.connect(actors.erase)
	battle.start(true)
	var tower = actors.actors[battle.towers[0].id]
	check(tower.meshes.is_empty() and tower.has_node("BaseMesh") and tower.has_node("Decor")
		and not tower.fracture.visible,"tower parts replace generated meshes")
	check(tower.gem.position.is_equal_approx(Vector3.UP*3.35) and tower.emitter.position==tower.gem.position,
		"crystal and emitter share their tower pivot")
	check(is_equal_approx(tower.hp_anchor.position.y,5.72) and
		actors.anchor(battle.towers[0]).is_equal_approx(tower.global_position+Vector3.UP*5.72),
		"HP marker offset reaches HUD position")
	check(tower.origin.position.is_equal_approx(Vector3(0.5,3.6,0.5)),
		"projectile marker offset is independent of emitter")
	check(tower.destruction.position.is_equal_approx(Vector3.UP*1.92),"destruction anchor")
	var red = actors.actors[battle.towers[3].id]
	check(red.meshes[0].material_override==chrome and tower.dye!=chrome,
		"team material affects only requested team")
	var guardian := battle.add_unit("guardian",2,Vector2.ZERO)
	var monster = actors.actors[guardian.id]
	check(monster.whole.name=="monster" and monster.meshes.is_empty(),"whole monster scene")
	check(monster.hp_anchor==monster.whole.get_node("HPAnchor") and monster.hp_anchor.position.y==7,
		"whole scene marker takes precedence over part slot")
	check(monster.destruction is Marker3D,"missing marker falls back to generated anchor")
	var soldier := battle.add_unit("ranged",1,Vector2.ZERO)
	var first = actors.actors[soldier.id]
	check(first.weapon.get_class()=="Node3D" and first.legs[0].get_class()=="Node3D"
		and first.legs[1] is MeshInstance3D,"minion weapon and one boot replace independently")
	battle.hurt(soldier,soldier.max_hp,battle.hero)
	battle.step(1.0/60.0,Vector2.ZERO)
	check(not first.visible and not actors.actors.has(soldier.id),"removed unit returns to pool")
	var another := battle.add_unit("ranged",1,Vector2.ONE)
	check(actors.actors[another.id]==first and first.visible and another.hp==another.max_hp,
		"replacement survives reuse with fresh simulation state")
	actors.queue_free()
	await process_frame
	await process_frame
	print("E12 replacement checks=",total," failures=",failures)
	quit(int(not failures.is_empty()))

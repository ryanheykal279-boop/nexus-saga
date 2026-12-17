extends Node3D

const COURT_PAINT := preload("res://assets/shaders/cel.gdshader")
const SIZES := [14.1, 7.9, 3.90]
const OFFSETS := [Vector3(5,14,12), Vector3(2.3,8.5,12), Vector3(0.6,2.4,12)]
@onready var hero = $Hero
@onready var camera: Camera3D = $Camera
var view := 0
var target := Vector3.ZERO
var floor_query := PhysicsRayQueryParameters3D.new()

func _ready() -> void:
	# Refresh support after hero movement in the same physics tick.
	process_physics_priority = 1
	var material := ShaderMaterial.new()
	material.shader = COURT_PAINT
	material.set_shader_parameter("rim_power", 0.025)
	for mesh: MeshInstance3D in $Courtyard.find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = material
		mesh.create_trimesh_collision()
	boot()

func set_view(index: int) -> void:
	view = posmod(index, 3)
	camera.size = SIZES[view]
	follow(1.0)

func follow(weight: float) -> void:
	var p: Vector3 = hero.position
	var focus := Vector3(clampf(p.x + 1.7, -10.5, 10.5), 1.05, clampf(p.z - 0.8, -4.8, 4.8))
	if view == 1:
		focus = p + Vector3(1.25,1.03,-0.25)
	elif view == 2:
		focus = p + Vector3.UP * 1.16
	if hero.state == &"DeathFall" and view != 0:
		camera.size = 4.7
		focus = p + Vector3.UP * 0.85 - hero.actor.basis.z.normalized() * 0.7
	else:
		camera.size = SIZES[view]
	target = target.lerp(focus, weight)
	camera.position = target + OFFSETS[view]
	camera.near = 0.1 if view == 0 else OFFSETS[view].length() - 3.0
	camera.look_at(target)

func support() -> void:
	# Sample the floor under the feet, including the raised courtyard seal.
	var h := -0.005
	for joint in ["Foot_L", "Foot_R", "Toe_L", "Toe_R"]:
		var sk: Skeleton3D = hero.skeleton
		var foot := sk.to_global(sk.get_bone_global_pose(sk.find_bone(joint)).origin)
		floor_query.from = Vector3(foot.x, 0.36, foot.z)
		floor_query.to = Vector3(foot.x, -0.1, foot.z)
		var hit := get_world_3d().direct_space_state.intersect_ray(floor_query)
		if hit:
			h = maxf(h, hit.position.y)
	hero.position.y = h + 0.003
	var ring: Node3D = hero.get_node("Selection")
	var radius := Vector2(hero.position.x,hero.position.z).length()
	var clearance := 0.128 if radius < 2.1 else (0.093 if radius < 4.9 else 0.005)
	ring.global_position.y = maxf(h + 0.01, clearance)

func _process(delta: float) -> void:
	follow(1.0 - exp(-(9.0 if view == 0 else 24.0) * delta))

func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo() and event.keycode in [KEY_1,KEY_2,KEY_3]:
		set_view(event.keycode - KEY_1)

const KIT := preload("res://prototype/marisa/kit.gd")
const DUMMY := preload("res://prototype/marisa/dummy.gd")
const SOUND := preload("res://prototype/marisa/sound.gd")
const RUNE := preload("res://prototype/marisa/rune.gdshader")
const ECHO := preload("res://prototype/marisa/MarisaHero_E08.tscn")
const KEYS := {KEY_SPACE:"A", KEY_Q:"Q", KEY_E:"E", KEY_SHIFT:"F", KEY_R:"R",
	KEY_H:"H", KEY_K:"K", KEY_G:"G", KEY_T:"T", KEY_P:"P", KEY_V:"V"}
var game := KIT.new()
var sound := SOUND.new()
var bots := []
var circles := []
var used := 0
var clone
var pinned := false
var point := Vector2.ZERO
var debug := false
var testing := false

func boot() -> void:
	add_child(sound)
	clone=ECHO.instantiate()
	add_child(clone)
	for material in clone.materials.values():
		material.set_shader_parameter("echo_image",true)
	clone.get_node("Selection").hide()
	clone.visible=false
	game.action.connect(animate)
	game.cue.connect(play_event)
	reset_stage()
	set_view(0)

func reset_stage() -> void:
	for bot in bots:
		bot.queue_free()
	bots.clear()
	sound.reset()
	hero.restore()
	pinned=false
	game.reset()
	place_hero()
	sync_visuals()

func place_hero() -> void:
	hero.position.x=game.pos.x
	hero.position.z=game.pos.y

func play_event(event: String, location: Vector2) -> void:
	sound.event(event,game.tick)
	if event=="dash":
		clone.actor.rotation.y=0.35
	if event=="trap":
		game.log_event("Q   Perangkap aktif")
	if event=="idle":
		game.log_event("Idle")
	if event=="mark":
		game.effect("glint",location,19)

func animate(code: String, location: Vector2) -> void:
	var clip: StringName = {"A":"BasicAttack","H":"HitReaction","K":"DeathFall","F":"Run"}.get(code,"SkillCast1")
	hero.perform(clip,location-game.pos)

func goal() -> Vector2:
	if pinned:
		return point
	var enemy := game.nearest(game.pos,99.0)
	return enemy.p if not enemy.is_empty() else game.pos+Vector2(3,0)

func select_ground(pixel: Vector2) -> void:
	var hit = Plane(Vector3.UP,0.06).intersects_ray(camera.project_ray_origin(pixel),camera.project_ray_normal(pixel))
	if hit!=null:
		point=Vector2(hit.x,hit.z).clamp(-KIT.LIMIT,KIT.LIMIT)
		pinned=true

func command(code: String) -> void:
	match code:
		"G":
			reset_stage()
		"H":
			game.hurt(225)
		"K":
			game.hurt(game.hp)
		"T":
			var anchor := point if pinned else Vector2(0.65,-0.45)
			for row in [0,1,-1,2,-2,3,-3,4,-4]:
				for col in [0,1,-1,2,3,-2,4,-3]:
					var where: Vector2 = (anchor+Vector2(2.0,-0.83)*col+Vector2(0.83,2)*row).clamp(-KIT.LIMIT,KIT.LIMIT)
					if game.nearest(where,1.15,false).is_empty() and where.distance_to(game.pos)>1.1:
						game.add_enemy(where)
						return
			game.log_event("Pilih ruang kosong")
		"P":
			game.pursuit=not game.pursuit
			game.log_event("Ronda aktif" if game.pursuit else "Ronda berhenti")
		"V":
			var d := game.nearest(goal(),99.0,false)
			if not d.is_empty():
				d.hidden=not d.hidden
				game.log_event("Samaran M%d  %s" % [d.id,"ON" if d.hidden else "OFF"])
		_:
			game.cast(code,goal())

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in KEYS:
			command(KEYS[event.keycode])
		elif event.keycode==KEY_L:
			debug=not debug
		elif event.keycode==KEY_ESCAPE:
			pinned=false
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_RIGHT:
		pinned=false

func _physics_process(_delta: float) -> void:
	if not testing:
		advance()
	support()

func advance() -> void:
	if game.hp>0 and game.pending.is_empty() and game.dash.is_empty():
		var x := int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
		var y := int(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))-int(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP))
		var axis: Vector2 = hero.stick if hero.stick.length()>0.18 else Vector2(x,y)
		if axis.length()>0.0:
			game.last_input=game.tick
			if hero.state not in hero.LOOPS:
				hero.perform(&"Run",Vector2.ZERO)
		hero.drive(axis,axis.length()>0.73,1.0/60.0)
		var next := Vector2(hero.position.x,hero.position.z)
		var near := game.nearest(next,0.93,false)
		if near.is_empty() or next.distance_to(near.p)>=game.pos.distance_to(near.p):
			game.pos=next
	game.step()
	sound.advance(game.tick)
	place_hero()
	sync_visuals()

func circle(p: Vector2, radius: float, mode: int, opacity := 1.0) -> void:
	if circles.size()==used:
		var mesh := MeshInstance3D.new()
		mesh.mesh=PlaneMesh.new()
		var mat := ShaderMaterial.new()
		mat.shader=RUNE
		mesh.material_override=mat
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mesh)
		circles.append(mesh)
	var obj: MeshInstance3D = circles[used]
	used+=1
	obj.visible=true
	obj.position=Vector3(p.x,0.134+used*0.001,p.y)
	obj.scale=Vector3(radius*1.09,1,radius*1.09)
	var material: ShaderMaterial = obj.material_override
	material.set_shader_parameter("age",game.tick/60.0)
	material.set_shader_parameter("mode",mode)
	material.set_shader_parameter("fade",opacity)

func sync_visuals() -> void:
	used=0
	if not game.zone.is_empty():
		circle(game.zone.p,5.5,2,minf(1.0,(game.zone.end-game.tick)/22.0))
	for trap in game.traps:
		circle(trap.p,1.05,1,0.54)
	if not game.pending.is_empty() and game.pending.code!="A":
		circle(game.pending.p,KIT.SKILLS[game.pending.code].size,0)
	clone.visible=not game.mirror.is_empty()
	if clone.visible:
		clone.position=Vector3(game.mirror.p.x,0.075,game.mirror.p.y)
		circle(game.mirror.p,1.04,5)
	for i in game.enemies.size():
		if i==bots.size():
			var obj := DUMMY.new()
			add_child(obj)
			bots.append(obj)
		var d: Dictionary = game.enemies[i]
		bots[i].pose(d,game)
		if bots[i].visible and d.marks>0:
			circle(d.p,0.6+0.123*d.marks,5 if d.marks==3 else 4,0.46+0.18*d.marks)
	for e in game.fx:
		if e.kind in ["trap","plant","E","R","F","hit","strike"]:
			var t: float = float(game.tick-e.start)/(e.end-e.start)
			circle(e.p,e.radius*(0.3+0.7*sqrt(t)),3,1.0-t)
	for i in range(used,circles.size()):
		circles[i].visible=false

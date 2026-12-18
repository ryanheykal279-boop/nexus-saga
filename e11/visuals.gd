extends Node3D
const PROP = preload("res://e11/prop.tscn")
const MARISA = preload("res://prototype/marisa/MarisaHero_E08.tscn")
const HANA = preload("res://roster/hana/display.gd")
@export var replacements: Dictionary[String,PackedScene] = {}
var actors := {}
var library := {}
var marisa
var hana
var model := Node3D.new()
var prior_motion := false

func setup(jester: bool) -> void:
	add_child(model)
	if jester:
		marisa = MARISA.instantiate()
		model.add_child(marisa)
	else:
		hana = HANA.new()
		if not hana.attach(model):
			push_error("Hana • gagal memuatkan model")
			return
		hana.actor.scale = Vector3.ONE*1.3

func create(u: Dictionary) -> void:
	if u.kind=="hero":
		return
	var key := "%s_%d" % [u.kind,u.team]
	var node: Node3D
	if replacements.has(key):
		node = replacements[key].instantiate()
	else:
		if not library.has(key):
			var shape = PROP.instantiate()
			shape.build(u.kind,u.team)
			library[key] = shape.geometry.mesh
			shape.free()
		var actor := MeshInstance3D.new()
		actor.mesh = library[key]
		actor.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		actor.material_override = mat
		node = actor
	actors[u.id] = node
	add_child(node)

func erase(id: int) -> void:
	if actors.has(id):
		actors[id].queue_free()
		actors.erase(id)

func animate(code: String, dir: Vector2) -> void:
	if marisa and code!="impact":
		var clip := &"DeathFall" if code=="death" else (&"BasicAttack" if code=="A" else &"SkillCast1")
		marisa.perform(clip,dir)
	elif hana and code not in ["death","impact"]:
		var tween := create_tween()
		tween.tween_property(hana.actor,"position:y",0.15,0.07)
		tween.tween_property(hana.actor,"position:y",0.0,0.15)

func sync(w,cam: Camera3D,dt: float) -> void:
	for u in w.units:
		if u.kind=="hero":
			continue
		var actor: Node3D = actors[u.id]
		var h := 0.08
		if u.team==2:
			h += 0.1+0.1*sin(w.age*3+u.id)
		actor.position = Vector3(u.p.x,h,u.p.y)
		if not u.structure:
			actor.rotation.y = atan2(u.face.x,u.face.y)
	var t := clampf(1.0-w.spawn_left/w.rules.spawn_seconds,0,1)
	model.position = Vector3(w.hero.p.x,0.09+pow(1.0-t,3)*3.0,w.hero.p.y)
	model.visible = w.hero.hp>0 or w.respawn>w.rules.respawn_seconds-1.0
	model.scale = Vector3.ONE*maxf(0.05,smoothstep(0,0.6,t))
	var body: Node3D = marisa.actor if marisa else hana.actor
	body.rotation.y = lerp_angle(body.rotation.y,atan2(w.heading.x,w.heading.y),1-exp(-18*dt))
	if hana:
		hana.control.automatic(cam)
	elif marisa.state in marisa.LOOPS:
		var clip := &"Run" if w.moving else &"Idle"
		if marisa.state!=clip:
			marisa._start(clip,0.1)

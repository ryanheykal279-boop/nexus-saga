extends Node3D
const Actor = preload("res://e12/actors/actor.gd")
const Effects = preload("res://e12/actors/effects.gd")
const Shrine = preload("res://e12/actors/sanctuary.gd")
const Legion = preload("res://e12/actors/legion.gd")
const Terrain = preload("res://e12/terrain.gd")
const Enamel = preload("res://e12/actors/enamel.gdshader")
const PALETTES = [
	[Color("16307c"),Color("05abff"),Color("80fffd")],
	[Color("89103b"),Color("ff3757"),Color("ffb486")],
	[Color("561184"),Color("aa49f3"),Color("ff8ff5")],
]
const MARISA = preload("res://prototype/marisa/MarisaHero_E08.tscn")
const HANA = preload("res://roster/hana/display.gd")
@export var replacements: Dictionary[String,PackedScene] = {}
@export var team_materials: Dictionary[int,Material] = {}
var actors := {}
var materials := []
var reserve := {}
var effects := Effects.new()
var library := {}
var marisa
var stride := 1.0
var lift: Tween
var hana
var model := Node3D.new()


func setup(jester: bool) -> void:
	add_child(model)
	for i in 3:
		if team_materials.get(i):
			materials.append(team_materials[i])
			continue
		var mat := ShaderMaterial.new()
		mat.shader = Enamel
		mat.set_shader_parameter("shadow",PALETTES[i][0])
		mat.set_shader_parameter("dye",PALETTES[i][1])
		mat.set_shader_parameter("glint",PALETTES[i][2])
		materials.append(mat)
	add_child(effects)
	effects.setup(materials)
	if jester:
		marisa = MARISA.instantiate()
		model.add_child(marisa)
	else:
		hana = HANA.new()
		if not hana.attach(model):
			push_error("Hana • gagal memuatkan model")
			return
		hana.actor.scale = Vector3.ONE*1.3

func geometry(kind: String, part: String) -> Mesh:
	var key := kind+"/"+part
	if not library.has(key):
		if kind in ["base","tower"]:
			library[key] = Shrine.new().build(kind,part)
		else:
			library[key] = Legion.new().build(kind,part)
	return library[key]

func create(u: Dictionary) -> void:
	if u.kind=="hero":
		return
	var key := "%s_%d" % [u.kind,u.team]
	var actor: Actor
	if not reserve.has(key):
		reserve[key] = []
	if reserve[key].is_empty():
		actor = Actor.new()
		actor.configure(self,u,key)
		add_child(actor)
	else:
		actor = reserve[key].pop_back()
	actors[u.id] = actor
	actor.activate(u,Terrain.height(u.p))

func erase(id: int) -> void:
	if not actors.has(id):
		return
	var a: Actor = actors[id]
	if a.visible:
		effects.disintegrate(a.destruction.global_position,a.position.y,a.team,a.kind)
	a.deactivate()
	reserve[a.key].append(a)
	actors.erase(id)

func anchor(u: Dictionary) -> Vector3:
	if actors.has(u.id):
		return actors[u.id].hp_anchor.global_position
	return Vector3(u.p.x,Terrain.height(u.p)+3.1,u.p.y)

func collapse(t: float,core: Dictionary) -> void:
	actors[core.id].collapse(t,effects)
	effects.active = 0
	effects.finish()

func animate(code: String, dir: Vector2) -> void:
	if marisa and code!="impact":
		var clip := &"DeathFall" if code=="death" else (&"BasicAttack" if code=="A" else &"SkillCast1")
		marisa.perform(clip,dir)
	elif hana and code not in ["death","impact"]:
		if lift and lift.is_valid(): lift.kill()
		lift = create_tween()
		lift.tween_property(hana.actor,"position:y",0.15,0.07)
		lift.tween_property(hana.actor,"position:y",0.0,0.15)

func sync(w,cam: Camera3D,dt: float) -> void:
	effects.begin(cam,dt)
	for u in w.units:
		if u.kind!="hero":
			actors[u.id].present(u,Terrain.height(u.p),w.age,dt,effects)
	effects.impact(w.fx,actors)
	var ground := Terrain.height(w.hero.p)
	if w.hero.hp>0:
		effects.contact(Vector3(w.hero.p.x,ground,w.hero.p.y),.847)
	effects.finish()
	var t := clampf(1.0-w.spawn_left/w.rules.spawn_seconds,0,1)
	model.position = Vector3(w.hero.p.x,ground+0.09+pow(1.0-t,3)*3.0,w.hero.p.y)
	model.visible = w.hero.hp>0 or w.respawn>w.rules.respawn_seconds-1.0
	model.scale = Vector3.ONE*1.18*maxf(0.05,smoothstep(0,0.6,t))
	var body: Node3D = marisa.actor if marisa else hana.actor
	var facing := atan2(w.heading.x,w.heading.y)
	var turn := lerpf(14.0,25.0,smoothstep(0.3,1.8,absf(angle_difference(body.rotation.y,facing))))
	body.rotation.y = lerp_angle(body.rotation.y,facing,1-exp(-turn*dt))
	if hana:
		hana.control.automatic(cam)
	elif marisa.state in marisa.LOOPS:
		# Hysteresis avoids cycling near the jog threshold. Preserve the
		# normalized stride when changing between authored movement loops.
		var run := stride > (0.47 if marisa.state==&"Run" else 0.60)
		var clip := (&"Run" if run else &"Walk") if w.moving else &"Idle"
		if marisa.state!=clip:
			var locomotion: bool = marisa.state!=&"Idle" and clip!=&"Idle"
			var phase := 0.0
			if locomotion:
				phase = marisa.player.current_animation_position / maxf(0.001,marisa.player.current_animation_length)
			marisa._start(clip,0.115)
			if locomotion:
				marisa.player.seek(phase*marisa.player.current_animation_length)

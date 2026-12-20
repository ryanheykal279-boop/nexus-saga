extends Node3D
## Pooled presentation object. No combat state is written back into battle.
const Shrine = preload("res://e12/actors/sanctuary.gd")
const TOOLS = {"melee":Vector3(.305,.759,.21),"ranged":Vector3(.305,.759,.21),
	"siege":Vector3(0,.883,0),"guardian":Vector3(0,1.674,0)}
const HEIGHT = {"tower":5.47,"base":5.16,"melee":1.96,"ranged":1.97,"siege":1.92,
	"guardian":4.15,"wisp":2.07,"elite":2.32}
const Y = Vector3.UP
var key: String
var team: int
var kind: String
var whole: Node3D
var body: Node3D
var emitter: Node3D
var gem: Node3D
var fracture: Node3D
var weapon: Node3D
var legs: Array[Node3D] = []
var hp_anchor: Node3D
var origin: Node3D
var destruction: Node3D
var meshes: Array[MeshInstance3D] = []
var _groups := []
var _instanced := false
var current_hit: Material
var strike_point := Vector3.ZERO
var phase := 0.0
var dye: Material
var slots: Dictionary

func mount(part: String, mesh: Mesh, offset:=Vector3.ZERO) -> Node3D:
	var n: Node3D
	var packed: PackedScene = slots.get(key+"/"+part)
	if packed:
		n = packed.instantiate()
	elif mesh:
		var visual := MeshInstance3D.new()
		visual.mesh = mesh
		visual.material_override = dye
		visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		meshes.append(visual)
		n = visual
	else:
		n = Marker3D.new()
	n.name = part
	n.position += offset
	add_child(n)
	return n

func marker(part: String, offset: Vector3) -> Node3D:
	if whole and whole.has_node(part):
		return whole.get_node(part)
	return mount(part,null,offset)

func configure(visuals, u: Dictionary, scene_key: String) -> void:
	key = scene_key
	team = u.team
	kind = u.kind
	slots = visuals.replacements
	dye = visuals.materials[team]
	var h: float = HEIGHT[kind]
	var muzzle := Y*.91+Vector3.BACK*.32
	var center := Y*.73
	if u.structure:
		muzzle = Y*Shrine.H[kind]
		center = Y*1.92
	elif kind=="siege":
		muzzle = Vector3(0,1.083,.731)
	elif kind=="ranged":
		muzzle = Vector3(.305,1.441,.396)
	if slots.get(key):
		whole = slots[key].instantiate()
		add_child(whole)
	elif u.structure:
		mount("BaseMesh",visuals.geometry(kind,"BaseMesh"))
		mount("Decor",visuals.geometry(kind,"Decor"))
		gem = mount("TeamCrystal",visuals.geometry(kind,"TeamCrystal"),muzzle)
		emitter = mount("Emitter",visuals.geometry(kind,"Emitter"),muzzle)
		fracture = mount("Fractures",visuals.geometry(kind,"Fractures"))
		fracture.hide()
	else:
		body = mount("Body",visuals.geometry(kind,"Body"))
		if kind in TOOLS:
			weapon = mount("Weapon",visuals.geometry(kind,"Weapon"),TOOLS[kind])
		if kind in ["ranged","melee"]:
			for s in [-1,1]:
				legs.append(mount("Boot%d"%s,visuals.geometry(kind,"Boot"),Vector3(.116*s,.551,0)))
	# Keep the animated pivots, team appearance and the replacement API.
	# Only the original, opaque minion parts are safe to instance.
	if u.minion and slots.is_empty() and not visuals.team_materials.has(team):
		for part in meshes:
			_groups.append(visuals.effects.part(team,part.mesh))
	origin = marker("ProjectileOrigin",muzzle)
	hp_anchor = marker("HPAnchor",Y*h)
	destruction = marker("DestructionVFX",center)

func activate(u: Dictionary, floor_y: float) -> void:
	position = Vector3(u.p.x,floor_y,u.p.y)
	rotation.y = 0.0 if u.structure else atan2(u.face.x,u.face.y)
	phase = float(u.id)
	visible = not u.hidden or u.sight>0
	process_mode = Node.PROCESS_MODE_INHERIT
	if whole and whole.has_method("activate"):
		whole.activate(u,dye)

func deactivate() -> void:
	if whole and whole.has_method("deactivate"):
		whole.deactivate()
	process_mode = Node.PROCESS_MODE_DISABLED
	visible = false
	# Pool entries may next appear off camera or in a hit flash. Return
	# their individual meshes before the next frame rebuilds the streams.
	if _instanced:
		_instance_parts(false)
	strike_point = Vector3.ZERO
	flash(null)

func flash(mat: Material) -> void:
	if current_hit==mat:
		return
	current_hit = mat
	for n in meshes:
		n.material_overlay = mat

func _instance_parts(enabled: bool) -> void:
	if enabled:
		for group in _groups:
			# Leave space for both mirrored boots even on the last actor.
			if group.used+2 > group.multimesh.instance_count:
				enabled = false
				break
	if enabled:
		var pose := transform
		for i in meshes.size():
			_groups[i].submit(pose * meshes[i].transform)
	if enabled != _instanced:
		_instanced = enabled
		for part in meshes:
			part.visible = not enabled

func present(u: Dictionary, floor_y: float, age: float, dt: float, fx) -> void:
	var travel := Vector2(position.x,position.z).distance_to(u.p)
	var lift := 1.65*sin(PI*u.air/1.5)
	position = Vector3(u.p.x,floor_y+lift,u.p.y)
	visible = not u.hidden or u.sight>0
	if not visible:
		return
	if not u.structure:
		rotation.y = lerp_angle(rotation.y,atan2(u.face.x,u.face.y),1-exp(-27*dt))
	if whole and whole.has_method("present"):
		whole.present(u,age,dt)
	if not fx.in_view(u.p):
		# The game may cut directly from a distant hit to the finale.
		# Don't freeze a bright overlay for the entire camera flight.
		if current_hit:
			flash(null)
		# Let the renderer handle distant meshes individually. They will
		# still be present if the camera cuts to the core during a finale.
		if _instanced:
			_instance_parts(false)
		return
	var floor_point := Vector3(u.p.x,floor_y,u.p.y)
	fx.contact(floor_point,u.radius*1.31)
	var wave := sin(age*3+u.id)
	var strike: float = u.strike
	var prep: float = u.windup
	flash(fx.flash if u.hit>.64 else (fx.dim if u.hit>.18 else null))
	if gem:
		gem.rotation.y = age*.47
		gem.position.y = Shrine.H[kind]+wave*.069+prep*.19
		gem.scale = Vector3.ONE*(1+prep*.18+strike*.21)
		emitter.rotation.y = age*1.34
		emitter.scale = Vector3.ONE*(1.0+.35*strike)
		var frac: float = u.hp/u.max_hp
		fracture.visible = frac<.55
		if fracture.visible:
			fracture.rotation.y = gem.rotation.y
			fracture.position.y = gem.position.y-Shrine.H[kind]
			fracture.scale = Vector3(1,.58 if frac>.26 else 1,1)
			fracture.position.y += (1-fracture.scale.y)*Shrine.H[kind]
		fx.glow(gem.global_position+fx.view_basis.z*.48,team,(2.86 if kind=="base" else 1.68)+wave*.18)
	elif body:
		phase += travel*4.81
		var gait := sin(phase)*minf(1,travel/maxf(.001,dt))
		var bob := .036*absf(gait)+.019+.019*wave
		if kind in ["guardian","wisp"]:
			bob += .121+.106*wave
		if kind=="siege":
			bob *= .26
		var recoil: float = strike*.179-prep*.112-u.hit*.074
		body.position = Vector3(0,bob,recoil)
		body.rotation.x = recoil*.68-.074*lift
		body.rotation.z = gait*.047
		if weapon:
			weapon.position = TOOLS[kind]+body.position
			weapon.rotation.x = strike*.71-prep*.63
			if kind=="siege":
				weapon.rotation.x = -prep*.49-strike*.21
				weapon.position.z -= .274*strike
			elif kind=="guardian":
				weapon.rotation.x = prep*.86-strike*.35
			elif kind=="melee":
				weapon.rotation.y = .23+prep*.68-strike*1.27
		if legs:
			legs[0].rotation.x = gait*.56
			legs[1].rotation.x = -gait*.56
	if not _groups.is_empty():
		# Draw hit overlays individually until the flash has faded.
		_instance_parts(current_hit==null and fx.on_screen(position+Y*0.85,1.4))
	if prep>0:
		if team==2:
			strike_point = Vector3(u.aim_at.x,floor_y+.61,u.aim_at.y)
			fx.glow(position+Y*(1.63 if kind=="guardian" else .89),team,1.42*prep)
		fx.attack(u,origin.global_position)

func collapse(t: float, fx) -> void:
	visible = t<.65
	if not visible:
		return
	if whole and whole.has_method("collapse"):
		whole.collapse(t)
	if gem:
		var charge := smoothstep(.0,.65,t)
		gem.rotation.y += .02*charge
		fracture.show()
		fracture.scale = Vector3.ONE
		fracture.rotation.y = gem.rotation.y
		fracture.position.y = gem.position.y-Shrine.H[kind]
		emitter.scale = Vector3.ONE*(1+charge*.66)
		flash(fx.flash if charge>.68 else (fx.dim if sin(t*41)>0 else null))

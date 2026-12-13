class_name Presentation
extends Node3D

const SPIRIT := preload("res://assets/models/training_spirit.glb")
const COURT := preload("res://assets/models/courtyard.glb")
const CEL := preload("res://assets/shaders/cel.gdshader")
const INK := preload("res://assets/shaders/outline.gdshader")
const CYAN := Color("28ffea")
const RED := Color("ff5264")
const GOLD := Color("ffda8a")

var actors: Dictionary[Fighter, Node3D] = {}
var animators: Dictionary[Fighter, AnimationPlayer] = {}
var elapsed := 0.0

func _ready() -> void:
	var water := PlaneMesh.new()
	water.size = Vector2(100, 100)
	var sea := _mesh(self, water, Color.WHITE, -1.4)
	var water_shader := ShaderMaterial.new()
	water_shader.shader = preload("res://assets/shaders/water.gdshader")
	sea.material_override = water_shader
	var floor_scene := COURT.instantiate()
	add_child(floor_scene)
	var surface := ShaderMaterial.new()
	surface.shader = CEL
	surface.set_shader_parameter("rim_power", 0.025)
	for mesh in floor_scene.find_children("*", "MeshInstance3D"):
		mesh.material_override = surface
	_add_petals()

func _add_petals() -> void:
	var petals := CPUParticles3D.new()
	petals.amount = 90
	petals.lifetime = 6
	petals.preprocess = 5
	petals.position.y = 6
	petals.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	petals.emission_box_extents = Vector3(18, 1, 8)
	petals.direction = Vector3(1, -0.8, 0.2)
	petals.spread = 20
	petals.initial_velocity_min = 1.2
	petals.initial_velocity_max = 2.4
	petals.gravity = Vector3(0, -0.18, 0)
	petals.angular_velocity_max = 180
	petals.angular_velocity_min = -180
	var petal := SphereMesh.new()
	petal.radius = 0.039
	petal.height = 0.16
	petal.radial_segments = 5
	petal.rings = 3
	petal.material = _flat(Color("ffd9e0"))
	petals.mesh = petal
	add_child(petals)

func _flat(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	if color.a < 1:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return material

func _mesh(parent: Node3D, shape: Mesh, color: Color, height: float) -> MeshInstance3D:
	var visual := MeshInstance3D.new()
	visual.mesh = shape
	visual.material_override = _flat(color)
	visual.position.y = height
	parent.add_child(visual)
	return visual

func _ring(parent: Node3D, radius: float, thickness: float, height: float, color: Color) -> MeshInstance3D:
	var torus := TorusMesh.new()
	torus.inner_radius = radius - thickness
	torus.outer_radius = radius
	torus.rings = 48
	torus.ring_segments = 6
	return _mesh(parent, torus, color, height)

func _crystal(unit: Fighter, color: Color) -> Node3D:
	var holder := Node3D.new()
	unit.add_child(holder)
	for index in 3:
		var plinth := CylinderMesh.new()
		plinth.top_radius = 1.52 - index * 0.19
		plinth.bottom_radius = plinth.top_radius
		plinth.height = 0.25
		plinth.radial_segments = 8
		_mesh(unit, plinth, [Color("253652"), GOLD, Color("384966")][index], 0.14 + index*0.25)
	for sign_y in [-1, 1]:
		var facet := CylinderMesh.new()
		facet.radial_segments = 5
		facet.height = 1.28
		facet.top_radius = 0 if sign_y == 1 else 0.82
		facet.bottom_radius = 0 if sign_y == -1 else 0.82
		_mesh(holder, facet, color if sign_y == 1 else color.darkened(0.32), 2.24+sign_y*0.64)
	_ring(holder, 1.16, 0.07, 2.24, GOLD).rotation.z = 0.45
	_ring(holder, 1.26, 0.042, 2.24, color).rotation.x = -0.39
	return holder

func register(unit: Fighter) -> void:
	var color := CYAN if unit.team == Fighter.Team.AZURE else RED
	if unit.is_base:
		actors[unit] = _crystal(unit, color)
		return
	var shadow := CylinderMesh.new()
	shadow.top_radius = 0.9
	shadow.bottom_radius = 0.9
	shadow.height = 0.01
	_mesh(unit, shadow, Color("10244279"), 0.14)
	_ring(unit, 0.94, 0.065, 0.16, color)
	var actor: Node3D = SPIRIT.instantiate()
	var surface := ShaderMaterial.new()
	surface.shader = CEL
	surface.set_shader_parameter("team_mask", true)
	surface.set_shader_parameter("team_color", color)
	var outline := ShaderMaterial.new()
	outline.shader = INK
	surface.next_pass = outline
	for mesh in actor.find_children("*", "MeshInstance3D"):
		mesh.material_override = surface
	unit.add_child(actor)
	actors[unit] = actor
	var player: AnimationPlayer = actor.find_child("AnimationPlayer", true, false)
	animators[unit] = player
	for clip in ["Idle", "Move"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	player.play("Idle")
	unit.cast.connect(_effect.bind(unit, color))

func animate(unit: Fighter, moving: bool, delta: float) -> void:
	var player := animators[unit]
	var actor := actors[unit]
	var direction := unit.facing
	actor.rotation.y = lerp_angle(actor.rotation.y, atan2(direction.x, direction.z), 1 - exp(-16 * delta))
	if player.current_animation != "Cast" or not player.is_playing():
		var next := "Move" if moving else "Idle"
		if player.current_animation != next:
			player.play(next, 0.1)

func _process(delta: float) -> void:
	elapsed += delta
	for unit in actors:
		if unit.is_base:
			actors[unit].rotate_y(delta * 0.7)
			actors[unit].position.y = sin(elapsed * 2.2) * 0.12

func _effect(kind: Ability.Kind, destination: Vector3, radius: float, unit: Fighter, color: Color) -> void:
	animators[unit].play("Cast", 0.04)
	var fx := Node3D.new()
	add_child(fx)
	fx.position = unit.position
	var tween := create_tween()
	match kind:
		Ability.Kind.STRIKE:
			var beam := BoxMesh.new()
			beam.size = Vector3(0.085, 0.085, maxf(0.1, destination.distance_to(unit.position)))
			var streak := _mesh(fx, beam, color, 0)
			streak.position.z = -beam.size.z/2
			fx.position.y = 1.24
			if not destination.is_equal_approx(unit.position):
				fx.look_at(destination + Vector3.UP * 1.24)
			tween.tween_property(streak, "scale:x", 0.02, 0.13)
		Ability.Kind.DASH:
			_ring(fx, 1, 0.08, 0.4, GOLD)
			tween.tween_property(fx, "position", destination, 0.18)
		Ability.Kind.NOVA:
			_ring(fx, 1, 0.033, 0.12, color)
			tween.tween_property(fx, "scale", Vector3.ONE * radius, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		Ability.Kind.RECOVER:
			_ring(fx, 1.1, 0.1, 0.2, Color("7bff9c"))
			tween.tween_property(fx, "position:y", 2.3, 0.52)
	tween.tween_callback(fx.queue_free)

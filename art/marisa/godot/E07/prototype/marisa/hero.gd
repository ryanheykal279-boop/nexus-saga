extends Node3D
## Self-contained rig preview. Commands only select animation clips.
const PAINT := preload("res://prototype/marisa/marisa.gdshader")
const PALETTE := preload("res://prototype/marisa/palette.json")
const LOOPS := [&"Idle", &"Walk", &"Run"]
const ACTIONS := [&"BasicAttack", &"SkillCast1", &"HitReaction", &"DeathFall"]
const SHORTCUTS := {KEY_SPACE: &"BasicAttack", KEY_Q: &"SkillCast1",
		KEY_H: &"HitReaction", KEY_K: &"DeathFall", KEY_R: &"Reset"}
const WALK_SPEED := 2.65
const RUN_SPEED := 5.5
const LIMIT := Vector2(12.5, 4.8)
@onready var actor: Node3D = $Model
@onready var player: AnimationPlayer = $Model/AnimationPlayer
@onready var skeleton: Skeleton3D = $Model/Skeleton3D
var materials := {}
var state: StringName = &"Idle"
var stick := Vector2.ZERO
var frozen := false
var spawn: Vector3

func _ready() -> void:
	spawn = position
	for code in PALETTE.data:
		var spec: Dictionary = PALETTE.data[code]
		var mat := ShaderMaterial.new()
		mat.shader = PAINT
		mat.resource_name = spec.title
		mat.set_shader_parameter("family", int(spec.family))
		for k in spec.inputs:
			var v: Variant = spec.inputs[k]
			if v is Array:
				v = Vector3(v[0], v[1], v[2])
			mat.set_shader_parameter(k, v)
		materials[code] = mat
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			var code := mesh.mesh.surface_get_material(i).resource_name
			mesh.set_surface_override_material(i, materials[code])
	for clip in LOOPS:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	player.animation_finished.connect(_ended)
	player.play(&"Idle")
	player.advance(0.0)
	# Standalone F6 preview. The arena supplies its own camera.
	if get_parent() == get_tree().root:
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 3.6
		add_child(cam)
		cam.position = Vector3(1.7, 2.1, 6)
		cam.look_at(global_position + Vector3.UP * 1.16)
		cam.current = true

func _ended(clip: StringName) -> void:
	if state == clip and clip != &"DeathFall":
		_start(&"Idle", 0.11)

func _start(clip: StringName, blend: float) -> void:
	state = clip
	player.play(clip, blend)

func command(clip: StringName) -> void:
	if frozen:
		return
	if clip == &"Reset":
		position = spawn
		stick = Vector2.ZERO
		actor.rotation.y = 0.0
		_start(&"Idle", 0.0)
		player.seek(0.0, true)
	elif state != &"DeathFall" and clip in ACTIONS:
		if state in LOOPS or clip in [&"DeathFall", &"HitReaction"]:
			_start(clip, 0.09)

func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo() and event.keycode in SHORTCUTS:
		command(SHORTCUTS[event.keycode])

func _physics_process(delta: float) -> void:
	if frozen or state not in LOOPS:
		return
	var x := int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
	var y := int(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)) - int(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP))
	var axis := stick if stick.length() > 0.18 else Vector2(x, y)
	drive(axis, Input.is_key_pressed(KEY_SHIFT) or stick.length() > 0.73, delta)

func drive(axis: Vector2, sprint: bool, delta: float) -> void:
	if frozen or state not in LOOPS:
		return
	if axis.length_squared() < 0.02:
		if state != &"Idle":
			_start(&"Idle", 0.14)
		return
	var input := Vector2.RIGHT.rotated(snappedf(axis.angle(), PI / 4.0))
	var cam := get_viewport().get_camera_3d()
	var right := cam.global_basis.x if cam else Vector3.RIGHT
	right.y = 0.0
	right = right.normalized()
	var dir := right * input.x + right.cross(Vector3.UP) * input.y
	var clip := &"Run" if sprint else &"Walk"
	if state != clip:
		var phase := player.current_animation_position if state != &"Idle" else 0.0
		_start(clip, 0.115)
		player.seek(phase)
	actor.rotation.y = lerp_angle(actor.rotation.y, atan2(dir.x, dir.z), 1.0 - exp(-18.0 * delta))
	position += dir * (RUN_SPEED if sprint else WALK_SPEED) * delta
	position.x = clampf(position.x, -LIMIT.x, LIMIT.x)
	position.z = clampf(position.z, -LIMIT.y, LIMIT.y)

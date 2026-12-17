extends Node3D

const COURT_PAINT := preload("res://assets/shaders/cel.gdshader")
const SIZES := [14.1, 3.72, 1.06]
const OFFSETS := [Vector3(5,14,12), Vector3(-7.3,5.9,12), Vector3(0.6,1.3,12)]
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
	set_view(0)

func set_view(index: int) -> void:
	view = posmod(index, 3)
	camera.size = SIZES[view]
	follow(1.0)

func follow(weight: float) -> void:
	var p: Vector3 = hero.position
	var focus := Vector3(clampf(p.x + 1.7, -10.5, 10.5), 1.05, clampf(p.z - 0.8, -4.8, 4.8))
	if view == 1:
		focus = p + Vector3.UP * 1.14
	elif view == 2:
		focus = p + Vector3.UP * 1.96
	if hero.state == &"DeathFall" and view != 0:
		camera.size = 4.7
		focus = p + Vector3.UP * 0.85 - hero.actor.basis.z.normalized() * 0.7
	else:
		camera.size = SIZES[view]
	target = target.lerp(focus, weight)
	camera.position = target + OFFSETS[view]
	camera.near = 0.1 if view == 0 else OFFSETS[view].length() - 3.0
	camera.look_at(target)

func _physics_process(_delta: float) -> void:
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

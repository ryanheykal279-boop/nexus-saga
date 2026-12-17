extends Node3D
## Presentation only. Training, its HUD, Fighter and the SpiritRig keep running.
const Display := preload("res://roster/hana/display.gd")
@onready var arena = $Training
var hana := Display.new()
var spirit: Node3D
var view := 0
var floor_ray := PhysicsRayQueryParameters3D.new()

func _ready() -> void:
	if not hana.attach(arena.hero):
		set_process(false)
		set_physics_process(false)
		return
	spirit = arena.visuals.actors[arena.hero]
	spirit.hide()
	hana.actor.scale = Vector3.ONE * 1.3
	for child in arena.visuals.get_children():
		if child.scene_file_path == "res://assets/models/courtyard.glb":
			for mesh in child.find_children("*", "MeshInstance3D", true, false):
				mesh.create_trimesh_collision()
	add_child(preload("res://roster/navigation.gd").new())
	process_physics_priority = 2

func _physics_process(_delta: float) -> void:
	var p: Vector3 = arena.hero.position
	floor_ray.from = p + Vector3.UP * 0.36
	floor_ray.to = p + Vector3.DOWN * 0.1
	var ground := get_world_3d().direct_space_state.intersect_ray(floor_ray)
	var height: float = ground.position.y if ground else 0.0
	hana.actor.position.y = height - hana.actor.get_aabb().position.y * hana.actor.scale.y
	hana.actor.rotation.y = spirit.rotation.y

func _process(_delta: float) -> void:
	var camera: Camera3D = arena.camera
	if view > 0:
		var focus: Vector3 = arena.hero.position + Vector3.UP * 1.12
		camera.position = focus + (Vector3(2.3,8.5,12) if view == 1 else Vector3(0.6,2.4,12))
		camera.look_at(focus)
	hana.control.automatic(camera)

func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	if event.keycode in [KEY_1, KEY_2, KEY_3]:
		view = event.keycode - KEY_1
		arena.camera.size = [14.1, 7.9, 3.9][view]
		arena.camera.near = [0.1, 11.5, 9.2][view]
		arena.camera.follow(arena.hero.position, 1.0)
	elif event.keycode == KEY_G:
		get_tree().call_deferred("reload_current_scene")

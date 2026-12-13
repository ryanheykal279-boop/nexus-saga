class_name MobaCamera
extends Camera3D

const OFFSET := Vector3(5, 14, 12)
var focus := Vector3.ZERO

func _ready() -> void:
	projection = PROJECTION_ORTHOGONAL
	size = 14.1
	current = true
	follow(Vector3.ZERO, 1.0)

func follow(target: Vector3, weight: float) -> void:
	var center := Vector3(clampf(target.x + 1.7, -10.5, 10.5), 1.05, clampf(target.z - 0.8, -4.8, 4.8))
	focus = focus.lerp(center, weight)
	position = focus + OFFSET
	look_at(focus)

func world_direction(input: Vector2) -> Vector3:
	var right := basis.x
	right.y = 0
	var down := basis.z
	down.y = 0
	return (right.normalized() * input.x + down.normalized() * input.y).limit_length()

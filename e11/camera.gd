extends Camera3D
const MIN_SIZE = 14.0
const MAX_SIZE = 29.0
var preferred := 18.0
var focus := Vector2.ZERO

func _ready() -> void:
	projection = PROJECTION_ORTHOGONAL
	size = preferred
	near = 0.1
	far = 120
	rotation_degrees.x = -56
	current = true

func follow(p: Vector2, dt: float, aiming: bool, shake := Vector2.ZERO) -> void:
	var k := 1.0-exp(-dt*9.0)
	focus = focus.lerp(p,k)
	var goal := maxf(22,preferred) if aiming else preferred
	size = lerpf(size,clampf(goal,MIN_SIZE,MAX_SIZE),k)
	# Fixed high boom keeps the camera above all towers and tree crowns.
	position = Vector3(focus.x+shake.x,0,focus.y+shake.y) + basis.z*38

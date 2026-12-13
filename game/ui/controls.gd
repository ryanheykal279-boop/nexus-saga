class_name ArenaControls
extends RefCounted

var stick_id := -1
var attack_id := -1
var stick := Vector2.ZERO
var viewport := Vector2(1280, 720)
var requests: Array[int] = []

func center() -> Vector2:
	return Vector2(154, viewport.y - 146)

func action_pos(index: int) -> Vector2:
	var offsets := [Vector2(123,122), Vector2(290,92), Vector2(247,221), Vector2(112,286)]
	return viewport - offsets[index]

func radius(index: int) -> float:
	return 80 if index == 0 else 52

func reset() -> void:
	stick_id = -1
	attack_id = -1
	stick = Vector2.ZERO
	requests.clear()

func press(id: int, point: Vector2) -> void:
	if point.distance_to(center()) <= 132 and stick_id == -1:
		stick_id = id
		drag(id, point)
		return
	for index in 4:
		if point.distance_to(action_pos(index)) <= radius(index) + 6:
			if index == 0 and attack_id == -1:
				attack_id = id
			requests.append(index)
			return

func drag(id: int, point: Vector2) -> void:
	if id == stick_id:
		stick = ((point - center()) / 81.0).limit_length()
		if stick.length() < 0.13:
			stick = Vector2.ZERO

func release(id: int) -> void:
	if id == stick_id:
		stick_id = -1
		stick = Vector2.ZERO
	if id == attack_id:
		attack_id = -1

func movement() -> Vector2:
	if stick_id != -1:
		return stick
	return Vector2(int(Input.is_key_pressed(KEY_D)) - int(Input.is_key_pressed(KEY_A)),
		int(Input.is_key_pressed(KEY_S)) - int(Input.is_key_pressed(KEY_W))).limit_length()

func attacking() -> bool:
	return attack_id != -1 or Input.is_key_pressed(KEY_SPACE)

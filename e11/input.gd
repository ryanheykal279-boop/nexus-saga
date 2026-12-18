extends RefCounted
## Coordinates are in viewport units for both real touch and desktop testing.
var move_id := -1
var stick := Vector2.ZERO
var last := Vector2.ZERO
var basic_held := false
var basic_id := -1
var keys := {}

func clear(aim) -> void:
	move_id = -1
	stick = Vector2.ZERO
	basic_held = false
	basic_id = -1
	keys.clear()
	aim.cancel()

func axis() -> Vector2:
	return (stick+Vector2(int(keys.has(KEY_D))-int(keys.has(KEY_A)),
		int(keys.has(KEY_S))-int(keys.has(KEY_W)))).limit_length()

func handle(e: InputEvent, scene) -> void:
	var w = scene.sim
	var ui = scene.ui
	var aim = w.aim
	var pointer := -1
	var down := false
	var up := false
	var aborted := false
	var at := Vector2.ZERO
	if e is InputEventKey:
		if e.echo:
			return
		if e.pressed:
			keys[e.keycode] = true
		else:
			keys.erase(e.keycode)
		if scene.command_key(e):
			return
		var i: int = aim.KEYS.find(e.keycode)
		if i < 0:
			return
		pointer = 1000+i
		if e.pressed:
			if i == 0:
				basic_held = true
				basic_id = pointer
				w.basic()
			elif w.can_act() and aim.slot == -1:
				last = scene.get_viewport().get_mouse_position()
				if not aim.begin(w,i,pointer,scene.ground(last),true):
					scene.notice(aim.reason)
			return
		at = last
		up = true
	elif e is InputEventScreenTouch or e is InputEventScreenDrag:
		at = e.position
		pointer = e.index
		if e is InputEventScreenTouch:
			down = e.pressed
			up = not down
			aborted = e.canceled
	elif e is InputEventMouseButton or e is InputEventMouseMotion:
		at = e.position
		pointer = 900
		if e is InputEventMouseButton:
			if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
				aim.cancel()
				return
			if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				scene.zoom_by(-1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 1)
				return
			if e.button_index != MOUSE_BUTTON_LEFT:
				return
			down = e.pressed
			up = not down
		elif aim.world_cursor:
			pointer = aim.owner
			aim.dragged = true
	else:
		return
	if down:
		if scene.command_at(at) or not w.can_act():
			return
		if at.distance_to(ui.joy()) < 118 and move_id == -1:
			move_id = pointer
		else:
			for i in aim.specs.size():
				if at.distance_to(ui.button(i)) <= ui.radius(i)+5:
					if i == 0:
						basic_held = true
						basic_id = pointer
						w.basic()
					else:
						if aim.begin(w,i,pointer,at):
							last = at
						else:
							scene.notice(aim.reason)
					return
			scene.lock_at(at)
			return
	if pointer == move_id:
		stick = ((at-ui.joy())/64.0).limit_length()
		if up or aborted:
			move_id = -1
			stick = Vector2.ZERO
	elif pointer == basic_id and (up or aborted):
		basic_held = false
		basic_id = -1
	elif pointer == aim.owner and aim.slot >= 0:
		last = at
		var inside := Rect2(Vector2.ZERO,scene.get_viewport().get_visible_rect().size).has_point(at)
		var point: Vector2 = scene.ground(at) if aim.world_cursor else at
		if aborted:
			aim.cancel()
		elif up:
			if not aim.release(w,pointer,point,inside):
				scene.notice(aim.reason)
		else:
			aim.update(w,pointer,point,inside)

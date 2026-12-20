extends "res://e11/input.gd"
## E14 ownership guards. A move, an attack and a cast can coexist.
## Radius 64 is the travel used by the original E11 router.
const DEAD_RADIUS := 5.0 / 64.0

func handle(e: InputEvent, scene) -> void:
	var aim = scene.sim.aim
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		# Reserve the mouse/keyboard indices in the base router.
		if e.index < 0 or e.index >= 900:
			return
		var id: int = e.index
		if not e.position.is_finite() or (e is InputEventScreenTouch and e.canceled):
			# A system cancellation is authoritative even if the final
			# position or the pressed state cannot be trusted.
			if move_id == id:
				move_id = -1
				stick = Vector2.ZERO
			elif basic_id == id:
				basic_id = -1
				basic_held = false
			elif aim.owner == id:
				aim.cancel()
			return
		if e is InputEventScreenTouch and e.pressed:
			# Reject duplicate downs and never let a spare finger in a
			# captured control change target lock or steal ownership.
			if id == move_id or id == basic_id or id == aim.owner:
				return
			var ui = scene.ui
			if move_id >= 0 and e.position.distance_to(ui.joy()) < 118:
				return
			if basic_held and e.position.distance_to(ui.button(0)) <= ui.radius(0)+5:
				return
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed and basic_held and e.position.distance_to(scene.ui.button(0)) <= scene.ui.radius(0)+5:
			return
	elif e is InputEventKey and e.keycode == KEY_SPACE and e.pressed and basic_held:
		return
	super(e,scene)
	# Rescale only events that supplied a fresh axis. Wheel zoom, right-click
	# cancellation and keyboard-driven aiming can share pointer 900.
	if move_id == 900:
		if not ((e is InputEventMouseMotion and not aim.world_cursor) or
				(e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT)):
			return
	elif not (e is InputEventScreenTouch or e is InputEventScreenDrag) or e.index != move_id:
		return
	var radius := stick.length()
	if radius <= DEAD_RADIUS:
		stick = Vector2.ZERO
	else:
		var fraction := (radius-DEAD_RADIUS)/(1.0-DEAD_RADIUS)
		# Battle.step ignores speeds at or below 0.1.
		stick *= (0.11 + fraction*0.89)/radius

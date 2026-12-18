extends "res://prototype/marisa/hud.gd"
## One movement pointer and one action pointer. -1 is the desktop mouse.
const FREE := -2
const THROW := 132.0
const DEAD_ZONE := 12.0
const CENTRES := [Vector2(365,89),Vector2(317,226),Vector2(198,310),Vector2(74,328),Vector2(123,122)]
var action_id := FREE
var skill := ""
var origin := Vector2.ZERO
var travel := Vector2.ZERO
var canceling := false
var note := ""
var note_time := 0.0

func pivot() -> Vector2:
	return Vector2(154,size.y-146)

func button(i: int) -> Vector2:
	return size - CENTRES[i]

func radius(i: int) -> float:
	return [50.0,50.0,50.0,55.0,79.0][i]

func tab(i: int) -> Rect2:
	return Rect2(size.x/2-160+108*i,14,104,46)

func utility(i: int) -> Rect2:
	return Rect2(size.x-275+130*i,14,122,45)

func cancel_pos() -> Vector2:
	return size - Vector2(315,489)

func vitals() -> Vector2:
	return Vector2((size.x-155)*0.5,size.y-65)

func target_button() -> Rect2:
	return Rect2(vitals()+Vector2(103,-41),Vector2(117,82))

func project(p: Vector2, elevation := 0.12) -> Vector2:
	return super(p,elevation) - position

func aiming() -> bool:
	return skill != "" and skill != "A"

func dragging() -> bool:
	return aiming() and travel.length() > DEAD_ZONE

func destination() -> Vector2:
	var requested: Vector2 = arena.goal()
	if dragging():
		# Invert the ground projection (including tilt), then scale the
		# distance by thumb travel rather than the camera's current zoom.
		var right: Vector3 = arena.camera.basis.x
		var down: Vector3 = arena.camera.basis.z
		down.y = 0
		var tilt := maxf(0.1, absf(arena.camera.basis.z.y))
		var direction := right * travel.x + down.normalized() * (travel.y / tilt)
		# A thumb near a screen edge must still reach full range.
		var axis := travel.normalized()
		var limit := THROW
		for i in 2:
			if absf(axis[i]) > 0.001:
				var gap := size[i]-origin[i] if axis[i]>0 else origin[i]
				limit = minf(limit,(gap-12)/absf(axis[i]))
		var fraction := clampf((travel.length()-DEAD_ZONE)/maxf(limit-DEAD_ZONE,1),0,1)
		requested = game.pos + Vector2(direction.x,direction.z).normalized()*fraction*game.SKILLS[skill].reach
	return game.aim(skill,requested)

func hint(text: String) -> void:
	note = text
	note_time = 1.15

func clear_action() -> void:
	action_id = FREE
	skill = ""
	travel = Vector2.ZERO
	canceling = false

func release_all() -> void:
	clear_action()
	pointer = FREE
	hero.stick = Vector2.ZERO

func _process(delta: float) -> void:
	note_time = maxf(0,note_time-delta)
	if not arena.locked.is_empty() and not game.visible_enemy(arena.locked):
		arena.unlock()
	if arena.host.winner != -1 or game.hp <= 0:
		release_all()
	elif skill == "A" and game.cooldown("A") == 0 and game.pending.is_empty() and game.dash.is_empty():
		if not game.nearest(game.pos,game.SKILLS.A.reach).is_empty():
			arena.command("A")
	queue_redraw()

func begin_action(i: int, id: int, pos: Vector2) -> void:
	if action_id != FREE:
		return
	var code: String = CODES[i]
	if game.hp <= 0:
		return
	if game.cooldown(code) > 0 and code != "A":
		hint("%s   •   %.1f s" % [LABELS[i],game.cooldown(code)/60.0])
		return
	if game.mana < game.SKILLS[code].cost:
		hint("Mana tidak cukup")
		return
	action_id = id
	origin = pos
	skill = code
	if code == "A" and game.cooldown(code) == 0:
		if not game.cast("A",arena.goal()):
			hint("Tiada sasaran atau sedang melancar")

func end_touch(pos: Vector2, id: int, canceled: bool) -> void:
	if pointer == id:
		pointer = FREE
		hero.stick = Vector2.ZERO
	elif action_id == id:
		if aiming() and not canceled and arena.host.winner == -1 and game.hp > 0:
			drag(pos,id)
			if canceling:
				hint("Bidikan dibatalkan")
			elif not game.cast(skill,destination()):
				hint("Tunggu aksi selesai")
		clear_action()

func press(pos: Vector2, id: int, down: bool) -> void:
	if not down:
		end_touch(pos,id,false)
		return
	if not Rect2(Vector2.ZERO,size).has_point(pos):
		return
	if arena.host.winner != -1:
		if utility(1).has_point(pos) or Rect2(size/2-Vector2(170,62),Vector2(340,124)).has_point(pos):
			arena.get_parent().restart_match()
		return
	if pos.distance_to(pivot()) <= 132 and pointer == FREE:
		pointer = id
		drag(pos,id)
		return
	for i in 3:
		if tab(i).has_point(pos):
			arena.set_view(i)
			return
	for i in 2:
		if utility(i).has_point(pos):
			arena.command(["T","G"][i])
			return
	for i in CODES.size():
		if pos.distance_to(button(i)) <= radius(i)+7:
			begin_action(i,id,pos)
			return
	if aiming():
		if pos.distance_to(cancel_pos()) <= 60:
			clear_action()
			hint("Bidikan dibatalkan")
		return
	if target_button().has_point(pos):
		if arena.pinned:
			arena.unlock()
			hint("Sasaran automatik")
		else:
			var nearest: Dictionary = game.nearest(game.pos,game.SKILLS.R.reach)
			if nearest.is_empty():
				hint("Tiada musuh berdekatan")
			else:
				arena.lock_target(nearest)
	elif Rect2(22,14,239,62).has_point(pos):
		arena.debug = not arena.debug
	elif pos.y > 98 and pos.distance_to(pivot()) > 132 and not Rect2(vitals()-Vector2(220,47),Vector2(440,94)).has_point(pos):
		arena.pick_target(pos+position)

func drag(pos: Vector2, id: int) -> void:
	if id == pointer:
		hero.stick = ((pos-pivot())/81.0).limit_length()
	elif id == action_id and aiming():
		travel = pos-origin
		canceling = pos.distance_to(cancel_pos()) <= 60 or not Rect2(Vector2.ZERO,size).grow(8).has_point(pos)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.canceled:
			end_touch(event.position-position,event.index,true)
		else:
			press(event.position-position,event.index,event.pressed)
	elif event is InputEventScreenDrag:
		drag(event.position-position,event.index)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		press(event.position-position,-1,event.pressed)
	elif event is InputEventMouseMotion:
		drag(event.position-position,-1)
	elif (event is InputEventKey and event.keycode == KEY_ESCAPE and event.pressed) or (
			event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT and event.pressed):
		clear_action()
		arena.unlock()

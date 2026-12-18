extends RefCounted
## Planar XZ coordinates. A single pointer owns a cast, independently of movement.
const KIT = preload("res://prototype/marisa/kit.gd")
const KEYS = [KEY_SPACE, KEY_Q, KEY_E, KEY_F, KEY_R]
const LABELS = ["ATK","Q","E","F","R"]
const DEAD = 12.0
const STICK = 92.0
const CANCEL = 146.0

var specs := []
var remaining := [0.0,0.0,0.0,0.0,0.0]
var auto_target := true
var slot := -1
var owner := -1
var origin := Vector2.ZERO
var offset := Vector2.ZERO
var target := {}
var valid := false
var reason := ""
var dragged := false
var world_cursor := false

func _init(marisa: bool) -> void:
	if marisa:
		for key in ["A","Q","E","F","R"]:
			var data: Dictionary = KIT.SKILLS[key].duplicate()
			data.cd = float(data.cd) / 60.0
			data.code = key
			specs.append(data)
	else:
		specs = [
			{code="A", name="Strike", cost=0, cd=0.7, reach=6.5, size=0.0},
			{code="P", name="Pulse", cost=45, cd=4.0, reach=6.0, size=2.8},
			{code="S", name="Step", cost=30, cd=3.0, reach=3.8, size=0.6},
			{code="H", name="Restore", cost=85, cd=9.0, reach=0.0, size=1.5}
		]

func tick(dt: float) -> void:
	for i in specs.size():
		remaining[i] = maxf(0,remaining[i]-dt)

func cancel() -> void:
	slot = -1
	owner = -1
	valid = false
	target = {}
	dragged = false
	offset = Vector2.ZERO
	world_cursor = false

func available(w, i: int) -> bool:
	if not w.can_act() or i < 0 or i >= specs.size():
		reason = "Belum sedia"
	elif remaining[i] > 0:
		reason = "Skill belum pulih"
	elif w.mana < specs[i].cost:
		reason = "Mana tidak cukup"
	else:
		return true
	return false

func begin(w, i: int, pointer: int, at: Vector2, keyboard := false) -> bool:
	if slot != -1 or not available(w,i):
		return false
	slot = i
	owner = pointer
	origin = at
	world_cursor = keyboard
	update(w,pointer,at)
	return true

# For keyboard controls pass a ground point. Touch and mouse buttons use a virtual stick.
func update(w, pointer: int, at: Vector2, inside := true) -> void:
	if pointer != owner or slot < 0:
		return
	var data: Dictionary = specs[slot]
	var delta: Vector2 = at - (w.hero.p if world_cursor else origin)
	var length := delta.length()
	var directional: bool = data.code not in ["A","H"]
	target = {}
	valid = false
	reason = "Batal"
	if not inside or not at.is_finite() or (not world_cursor and length > CANCEL):
		return
	if not available(w,slot):
		return
	if data.code == "H":
		valid = w.hero.hp < w.hero.max_hp
		reason = "HP penuh"
		return
	if directional and ((not world_cursor and length > DEAD) or (world_cursor and not auto_target)):
		dragged = true
	if world_cursor and directional and dragged:
		if length > data.reach or length < 0.1:
			return
		offset = delta
	elif not world_cursor and dragged:
		if length < DEAD:
			return
		offset = delta.limit_length(STICK) * (data.reach / STICK)
	else:
		if directional and (not auto_target or dragged):
			reason = "Seret untuk membidik"
			return
		target = w.pick_target(data.reach,data.code!="Q")
		if target.is_empty():
			reason = "Tiada sasaran"
			return
		offset = target.p - w.hero.p
	if data.code in ["F","S"]:
		offset = w.field.trace(w.hero.p,offset,w.units,0.46) - w.hero.p
		if offset.length() < 0.15:
			reason = "Laluan terhalang"
			return
	elif data.code == "Q" and w.field.blocked(w.hero.p+offset,w.units,0.18):
		reason = "Tapak terhalang"
		return
	elif not w.field.inside(w.hero.p+offset):
		reason = "Di luar arena"
		return
	valid = true

func release(w, pointer: int, at: Vector2, inside := true) -> bool:
	if pointer != owner or slot < 0:
		return false
	update(w,pointer,at,inside)
	var accepted := valid
	if accepted:
		var data: Dictionary = specs[slot]
		w.mana -= data.cost
		remaining[slot] = data.cd
		w.execute(data, w.hero.p + offset, target)
	cancel()
	return accepted

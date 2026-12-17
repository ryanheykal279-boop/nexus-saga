extends "res://prototype/marisa/kit.gd"
## E08 owns the cast timeline. Only the guardian and red crystal have
## counterparts in training.gd. Ordinary dummies keep all E08 behaviour.
var guard: Dictionary
var crystal: Dictionary

func bind_fighter(unit: Fighter, label: String) -> Dictionary:
	var d := add_enemy(Vector2(unit.position.x, unit.position.z))
	d.p = Vector2(unit.position.x, unit.position.z)
	d.unit = unit
	d.title = label
	d.capacity = unit.max_health
	d.hp = unit.health
	return d

func attach(match_node: Node) -> void:
	enemies.clear()
	serial = 0
	guard = bind_fighter(match_node.guardian, "Penjaga")
	crystal = bind_fighter(match_node.enemy_base, "Kristal")
	logbook.clear()
	log_event("Musnahkan kristal merah")

func lured() -> bool:
	return not mirror.is_empty() and guard.p.distance_to(mirror.p) <= 7.0

func update_enemy(d: Dictionary) -> void:
	if not d.has("unit") or (not d.unit.is_base and lured()):
		super(d)

func apply(d: Dictionary, status: String, duration: int) -> void:
	if d.has("unit") and d.unit.is_base and status != "mark":
		return
	super(d, status, duration)

func damage(d: Dictionary, amount: int, source: String) -> void:
	super(d, amount, source)
	if not d.has("unit"):
		return
	# E08 has already computed damage and the Deception bonus. Forward
	# the final HP delta once, so the arena handles victory and respawn.
	var unit: Fighter = d.unit
	var change: int = d.hp - unit.health
	unit.health = d.hp
	unit.health_changed.emit(change)
	if unit.health == 0:
		unit.defeated.emit()

func in_zone(d: Dictionary) -> bool:
	if d.has("unit") and d.unit.is_base:
		return false
	return super(d)

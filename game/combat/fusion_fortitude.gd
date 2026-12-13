class_name FusionFortitude
extends RefCounted

# Experimental contract for two controllers sharing one stationary position.
const DURATION := 60.0
const RANGE := 80.0

var remaining := 0.0
var _participants: Array[Fighter] = []
var _roles: Dictionary[int, int] = {}

func begin(first: Fighter, second: Fighter, first_id: int, second_id: int) -> bool:
	if remaining > 0 or first == second or first_id == second_id or first.team != second.team:
		return false
	for fighter in [first, second]:
		if fighter.anchored or fighter.health <= 0 or fighter.slots.size() < 2:
			return false
	_participants = [first, second]
	_roles = {first_id: 0, second_id: 1}
	second.position = first.position
	for fighter in _participants:
		fighter.anchored = true
	remaining = DURATION
	return true

func fire(controller: int, units: Array[Fighter], bounds: Rect2) -> bool:
	if not _roles.has(controller) or not _alive():
		return false
	var index := _roles[controller]
	var owner := _participants[index]
	return owner.activate(index, units, bounds, RANGE)

func _alive() -> bool:
	for fighter in _participants:
		if not is_instance_valid(fighter) or fighter.health <= 0:
			return false
	return remaining > 0

func tick(delta: float) -> void:
	if remaining <= 0:
		return
	remaining = maxf(remaining - delta, 0)
	if not _alive():
		for fighter in _participants:
			if is_instance_valid(fighter):
				fighter.anchored = false
		remaining = 0
		_roles.clear()
		_participants.clear()

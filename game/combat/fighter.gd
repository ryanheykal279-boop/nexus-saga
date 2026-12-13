class_name Fighter
extends Node3D

signal health_changed(delta: int)
signal defeated
signal cast(kind: Ability.Kind, destination: Vector3, radius: float)

enum Team { AZURE, CRIMSON }

var team: Team
var max_health: int
var health: int
var armor: int
var speed: float
var facing := Vector3.RIGHT
var slots: Array[Ability] = []
var remaining: Array[float] = []
var anchored := false
var is_base := false

func setup(profile: HeroProfile, side: Team) -> void:
	team = side
	max_health = profile.max_health
	health = max_health
	armor = profile.armor
	speed = profile.speed
	slots = profile.loadout()
	remaining.resize(slots.size())
	remaining.fill(0.0)

func setup_base(side: Team, durability: int) -> void:
	team = side
	max_health = durability
	health = durability
	is_base = true
	anchored = true

func tick(delta: float) -> void:
	for i in remaining.size():
		remaining[i] = maxf(0, remaining[i] - delta)

func move(direction: Vector3, delta: float, bounds: Rect2) -> void:
	if health == 0 or anchored or direction.is_zero_approx():
		return
	facing = direction.normalized()
	_relocate(position + direction.limit_length() * speed * delta, bounds)

func _relocate(point: Vector3, bounds: Rect2) -> void:
	position = Vector3(clampf(point.x, bounds.position.x, bounds.end.x), 0,
		clampf(point.z, bounds.position.y, bounds.end.y))

func damage(power: int) -> void:
	if health == 0 or power <= 0:
		return
	var amount := mini(health, maxi(1, roundi(power * 100.0 / (100 + armor))))
	health -= amount
	health_changed.emit(-amount)
	if health == 0:
		defeated.emit()

func enemies_in_range(units: Array[Fighter], radius: float) -> Array[Fighter]:
	var targets: Array[Fighter] = []
	for other in units:
		if other.team != team and other.health > 0 and position.distance_to(other.position) <= radius:
			targets.append(other)
	targets.sort_custom(func(a: Fighter, b: Fighter):
		return position.distance_squared_to(a.position) < position.distance_squared_to(b.position))
	return targets

func activate(index: int, units: Array[Fighter], bounds: Rect2, bonus_range := 0.0) -> bool:
	if health == 0 or index < 0 or index >= slots.size() or remaining[index] > 0:
		return false
	var skill := slots[index]
	var destination := position
	var reach := maxf(skill.reach, bonus_range)
	match skill.kind:
		Ability.Kind.STRIKE, Ability.Kind.NOVA:
			var targets := enemies_in_range(units, reach)
			if targets.is_empty():
				return false
			if skill.kind == Ability.Kind.STRIKE:
				destination = targets[0].position
				facing = position.direction_to(destination)
				targets[0].damage(skill.power)
			else:
				for target in targets:
					target.damage(skill.power)
		Ability.Kind.DASH:
			if anchored:
				return false
			_relocate(position + facing * skill.reach, bounds)
		Ability.Kind.RECOVER:
			var gain := mini(skill.power, max_health - health)
			if gain <= 0:
				return false
			health += gain
			health_changed.emit(gain)
	remaining[index] = skill.cooldown
	cast.emit(skill.kind, destination, reach)
	return true

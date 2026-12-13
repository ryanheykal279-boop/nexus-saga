class_name HeroProfile
extends Resource

@export var id: StringName
@export_range(1, 10000) var max_health: int = 500
@export_range(0, 1000) var armor: int = 10
@export_range(0.0, 15.0) var speed: float = 5.5
@export var basic: Ability
@export var skills: Array[Ability]

func loadout() -> Array[Ability]:
	var slots: Array[Ability] = [basic]
	slots.append_array(skills)
	return slots

class_name Ability
extends Resource

enum Kind { STRIKE, NOVA, DASH, RECOVER }

@export var kind: Kind
@export_range(0, 10000) var power: int
@export_range(0.05, 120.0) var cooldown: float = 1.0
@export_range(0.0, 200.0) var reach: float = 1.0

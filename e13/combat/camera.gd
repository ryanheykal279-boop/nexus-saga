extends "res://e12/camera.gd"
## Reduced motion removes automatic zoom, kick and shake. Manual zoom stays live.
const Prefs = preload("res://e13/prefs.gd")

func arrive(p: Vector2) -> void:
	super(p)
	if Prefs.reduced:
		size = preferred

func finish() -> void:
	var before := preferred
	super()
	if Prefs.reduced:
		preferred = before

func follow(p: Vector2,dt: float,aiming: bool,shake := Vector2.ZERO) -> void:
	if Prefs.reduced:
		_horn = 0
		_aim_grace = 0
		_punch = 0
		aiming = false
		shake = Vector2.ZERO
	super(p,dt,aiming,shake)

extends "res://e11/targeting.gd"
## Retain the E11 release checks and input strings. Report rejected casts once,
## including explicit escape, right-click, focus loss and touch cancellation.
signal rejected(code: String, outcome: String, point: Vector2)
var _point := Vector2.ZERO
var _releasing := false

func begin(w, i: int, pointer: int, at: Vector2, keyboard := false) -> bool:
	if super(w,i,pointer,at,keyboard):
		return true
	if slot==-1 and i>=0 and i<specs.size():
		rejected.emit(specs[i].code,"blocked",w.hero.p)
	return false

func update(w, pointer: int, at: Vector2, inside := true) -> void:
	# A released thumb outside the stick, blocked mana or a lost target
	# must not leave the last valid landing marker stuck on the ground.
	if pointer==owner and slot>=0:
		offset = Vector2.ZERO
	super(w,pointer,at,inside)
	if pointer==owner and slot>=0:
		if valid and dragged and not world_cursor:
			# A single-precision stick scale can overshoot the advertised range.
			offset = offset.limit_length(specs[slot].reach)
		_point = w.hero.p + offset

func release(w, pointer: int, at: Vector2, inside := true) -> bool:
	if pointer!=owner or slot<0:
		return false
	var code: String = specs[slot].code
	_releasing = true
	var accepted := super(w,pointer,at,inside)
	_releasing = false
	if not accepted:
		var cancelled := reason=="Batal" or reason=="Seret untuk membidik"
		rejected.emit(code,"cancelled" if cancelled else "blocked",_point)
	return accepted

func cancel() -> void:
	if not _releasing and slot>=0:
		rejected.emit(specs[slot].code,"cancelled",_point)
	super()

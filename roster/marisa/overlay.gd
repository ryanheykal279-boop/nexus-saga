extends "res://prototype/marisa/hud.gd"

func _draw() -> void:
	super()
	var host = arena.host
	var mid := Vector2(size.x / 2, 79)
	panel(Rect2(mid - Vector2(168, 15), Vector2(336, 30)), INK, GOLD)
	for unit in [host.home, host.enemy_base]:
		var ally: bool = unit == host.home
		var at := mid + Vector2(-98 if ally else 98, 0)
		bar(at, 117, 7, float(unit.health) / unit.max_health, AQUA if ally else RED)
	var seconds := int(host.clock)
	caption("%02d:%02d" % [seconds / 60, seconds % 60], mid, 14, GOLD)
	if host.winner != -1:
		panel(Rect2(size/2 - Vector2(170, 62), Vector2(340, 124)), INK, GOLD)
		caption("Menang" if host.winner == Fighter.Team.AZURE else "Kalah", size/2 - Vector2(0, 22), 32, GOLD)
		caption("G   Main semula     •     Tab   Hero", size/2 + Vector2(0, 24), 16, PAPER)

func press(pos: Vector2, id: int, down: bool) -> void:
	if arena.host.winner == -1:
		super(pos, id, down)
	elif down and (Rect2(size.x - 145, 19, 122, 35).has_point(pos) or Rect2(size/2 - Vector2(170,62), Vector2(340,124)).has_point(pos)):
		arena.get_parent().restart_match()

extends Node3D
@onready var arena = $Training
## Private rules adapter. Both heroes enter an instance of training.tscn.
const Bridge := preload("res://roster/marisa/bridge.gd")
const Overlay := preload("res://roster/marisa/overlay.gd")
var bridge := Bridge.new()
var restarting := false

func _ready() -> void:
	arena.set_physics_process(false)
	arena.hud.process_mode = Node.PROCESS_MODE_DISABLED
	arena.hud.hide()
	arena.hud.toggle_pause.disconnect(arena._pause)
	for node in arena.hero.get_children():
		node.hide()
	arena.hero.max_health = bridge.game.LIFE
	arena.hero.health = arena.hero.max_health
	arena.hero.health_changed.connect(_incoming)
	bridge.name = "Marisa"
	arena.camera.name = "Camera"
	arena.remove_child(arena.camera)
	bridge.add_child(arena.camera)
	var model := bridge.ECHO.instantiate()
	model.name = "Hero"
	bridge.add_child(model)
	var overlay := Overlay.new()
	overlay.name = "HUD"
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bridge.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bridge)
	arena.hero.position = Vector3(bridge.game.pos.x, 0, bridge.game.pos.y)
	add_child(preload("res://roster/navigation.gd").new())

func _incoming(change: int) -> void:
	if change < 0:
		bridge.game.hurt(-change)

func restart_match() -> void:
	if not restarting:
		restarting = true
		get_tree().call_deferred("reload_current_scene")

func _physics_process(delta: float) -> void:
	if arena.winner != -1 or restarting:
		return
	var game = bridge.game
	var guard: Dictionary = game.guard
	arena.clock += delta
	var was_down: bool = arena.respawning.has(arena.hero)
	arena._revive(delta)
	if arena.guardian.health > 0 and guard.hp == 0:
		guard.hp = arena.guardian.health
		guard.marks = 0
		guard.until.clear()
		guard.hidden = false
		guard.p = Vector2(arena.guardian.position.x, arena.guardian.position.z)
	if was_down and arena.hero.health > 0:
		game.hp = arena.hero.health
		game.mana = game.MANA
		game.pos = Vector2(arena.hero.position.x, arena.hero.position.z)
		bridge.hero.restore()
		bridge.place_hero()
		game.cue.emit("reset", game.pos)
	for unit in arena.units:
		unit.tick(delta)
	bridge.advance()
	bridge.support()
	arena.hero.position = Vector3(bridge.hero.position.x, 0, bridge.hero.position.z)
	if arena.hero.health > 0 and game.hp == 0:
		arena.hero.health = 0
		arena.hero.defeated.emit()
	else:
		arena.hero.health = game.hp
	if arena.guardian.health > 0 and arena.winner == -1 and not game.lured():
		if game.active(guard, "stun") or game.active(guard, "air"):
			arena.visuals.animate(arena.guardian, false, delta)
		else:
			arena.guardian.anchored = game.active(guard, "root")
			arena.guardian.speed = arena.PROFILE.speed * (1.0 - game.slow(guard))
			var before: Vector3 = arena.guardian.position
			arena._drive_guardian(delta * game.speed_factor(guard))
			for dummy in game.enemies:
				if dummy.has("unit") or dummy.hp == 0:
					continue
				var next := Vector2(arena.guardian.position.x, arena.guardian.position.z)
				if next.distance_to(dummy.p) < minf(1.35, guard.p.distance_to(dummy.p)):
					arena.guardian.position = before
					break
			guard.p = Vector2(arena.guardian.position.x, arena.guardian.position.z)
	if arena.winner != -1:
		bridge.set_process_input(false)

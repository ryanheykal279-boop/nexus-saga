extends Node3D

const PROFILE: HeroProfile = preload("res://game/combat/training_spirit.tres")
const BOUNDS := Rect2(-14, -5.65, 28, 11.3)
const SPAWN := Vector3(-2.8, 0, 0.6)
const GUARD := Vector3(2.4, 0, -0.5)
const REVIVE_TIME := 4.0

var hero := Fighter.new()
var guardian := Fighter.new()
var home := Fighter.new()
var enemy_base := Fighter.new()
var units: Array[Fighter] = [hero, guardian, home, enemy_base]
var camera := MobaCamera.new()
var visuals := Presentation.new()
var hud := ArenaHud.new()
var clock := 0.0
var winner := -1
var paused := false
var respawning: Dictionary[Fighter, float] = {}
var ai_cooldown := 3.0

func _ready() -> void:
	add_child(visuals)
	add_child(camera)
	hero.setup(PROFILE, Fighter.Team.AZURE)
	guardian.setup(PROFILE, Fighter.Team.CRIMSON)
	home.setup_base(Fighter.Team.AZURE, 1000)
	enemy_base.setup_base(Fighter.Team.CRIMSON, 1000)
	home.position.x = -13
	enemy_base.position.x = 13
	hero.position = SPAWN
	guardian.position = GUARD
	guardian.facing = Vector3.LEFT
	for unit in units:
		add_child(unit)
		visuals.register(unit)
		unit.defeated.connect(_on_defeat.bind(unit))
		unit.health_changed.connect(_health_number.bind(unit))
	camera.follow(hero.position, 1.0)
	var layer := CanvasLayer.new()
	add_child(layer)
	hud.match_state = self
	layer.add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.toggle_pause.connect(_pause)
	hud.restart.connect(_restart)

func _pause() -> void:
	if winner == -1:
		paused = not paused
		hud.controls.reset()
		for player in visuals.animators.values():
			player.speed_scale = 0 if paused else 1

func _restart() -> void:
	get_tree().reload_current_scene()

func _health_number(delta: int, unit: Fighter) -> void:
	hud.add_number(unit, delta)

func _on_defeat(unit: Fighter) -> void:
	unit.hide()
	if unit.is_base:
		winner = Fighter.Team.AZURE if unit == enemy_base else Fighter.Team.CRIMSON
		hud.controls.reset()
	else:
		respawning[unit] = REVIVE_TIME
		if unit == hero:
			hud.controls.reset()

func _revive(delta: float) -> void:
	for unit in respawning.keys():
		respawning[unit] -= delta
		if respawning[unit] <= 0:
			respawning.erase(unit)
			unit.health = unit.max_health
			unit.position = Vector3(-10, 0, 0) if unit == hero else Vector3(10, 0, 0)
			unit.show()

func _physics_process(delta: float) -> void:
	if paused or winner != -1:
		return
	clock += delta
	_revive(delta)
	for unit in units:
		unit.tick(delta)
	var input := hud.controls
	var direction := camera.world_direction(input.movement())
	hero.move(direction, delta, BOUNDS)
	if hero.health > 0:
		for index in input.requests:
			if winner != -1:
				break
			if not hero.activate(index, units, BOUNDS) and hero.remaining[index] <= 0:
				hud.warn("full" if index == 3 else "range")
		if input.attacking() and winner == -1:
			hero.activate(0, units, BOUNDS)
	input.requests.clear()
	visuals.animate(hero, direction != Vector3.ZERO, delta)
	if guardian.health > 0 and winner == -1:
		_drive_guardian(delta)
	camera.follow(hero.position, 1.0 - exp(-9.0 * delta))

func _drive_guardian(delta: float) -> void:
	ai_cooldown -= delta
	var target := hero if hero.health > 0 and guardian.position.distance_to(hero.position) < 8 else home
	var distance := guardian.position.distance_to(target.position)
	var advance := distance > 4.8
	if advance:
		guardian.move(guardian.position.direction_to(target.position) * 0.4, delta, BOUNDS)
	elif ai_cooldown <= 0:
		if guardian.activate(0, units, BOUNDS):
			ai_cooldown = 1.65
	visuals.animate(guardian, advance, delta)

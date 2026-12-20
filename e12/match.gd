extends Node3D
const SELECT = "res://e12/select.tscn"
const SOUND = preload("res://prototype/marisa/sound.gd")
const HUD = preload("res://e12/hud.gd")
const Terrain = preload("res://e12/terrain.gd")
const EVENTS := {"A":"basic","Q":"trap_cast","E":"card_cast","F":"dash","R":"horn",
	"P":"zone","S":"dash","H":"mark","impact":"impact","death":"death"}
@export var jester := false
# Empty by default. Only founder-supplied recordings belong here.
@export var spawn_voice: AudioStream
@export var win_voice: AudioStream
var map := preload("res://e12/map.gd").new()
var wild := preload("res://e12/wild.gd").new()
var sim := preload("res://e12/battle.gd").new()
var pad := preload("res://e11/input.gd").new()
var camera := preload("res://e12/camera.gd").new()
var sound := SOUND.new()
var voice := AudioStreamPlayer.new()
var ui = HUD.new()
var final_point := Vector2.ZERO
var finale := 0.0
var changing := false
var message := ""
var message_left := 0.0
var stage = preload("res://e12/cinema/stage.gd").new()
var effects = preload("res://e12/effects.gd").new()
var hitstop := 0.0
var recoil := 0.0
@onready var actors = $Actors

func _ready() -> void:
	add_child(map)
	map.build(sim.field)
	add_child(wild)
	wild.build(sim.field,map.noise_atlas)
	add_child(camera)
	add_child(sound)
	add_child(voice)
	actors.setup(jester)
	add_child(stage)
	stage.setup()
	add_child(effects)
	sim.created.connect(actors.create)
	sim.removed.connect(actors.erase)
	sim.spawned.connect(arrive)
	sim.finished.connect(conclude)
	sim.action.connect(action)
	sim.feedback.connect(feedback)
	sim.start(jester)
	var layer := CanvasLayer.new()
	add_child(layer)
	ui.scene = self
	layer.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	actors.sync(sim,camera,0)
	effects.setup(self)
	stage.arrival(camera,sim.hero.p,jester,0)

func notice(text: String) -> void:
	message = text
	message_left = 1.15

func audio_enabled() -> bool:
	return DisplayServer.get_name()!="headless" and AudioServer.get_driver_name()!="Dummy"

func cue(recording: AudioStream, placeholder: String) -> void:
	if not audio_enabled():
		return
	voice.stop()
	if recording:
		voice.stream = recording
		voice.play()
	else:
		# TEMP non-vocal E08 sound, no generated speech.
		sound.channels[placeholder].play()

func arrive() -> void:
	drive = Vector2.ZERO
	pad.clear(sim.aim)
	camera.arrive(sim.hero.p)
	cue(spawn_voice,"mark" if jester else "zone")
	if jester:
		actors.marisa.restore()
		actors.marisa.perform(&"SkillCast1",Vector2.RIGHT)

func action(code: String) -> void:
	if sim.ended:
		return
	actors.animate(code,sim.heading)
	if audio_enabled():
		sound.channels[EVENTS[code]].play()
	if code=="death":
		pad.clear(sim.aim)
	elif code=="R":
		camera.horn(sim.hero.p+sim.aim.offset)

func feedback(code: String, outcome: String, _point: Vector2) -> void:
	if sim.ended or outcome!="hit":
		return
	if code=="R":
		hitstop = 0.065
		recoil = 0.14
		camera.impact(1.0)
	elif code in ["E","P","F"]:
		hitstop = maxf(hitstop,0.028)
		recoil = maxf(recoil,0.05)
		camera.impact(0.28)

func conclude(won: bool,point: Vector2) -> void:
	pad.clear(sim.aim)
	final_point = point
	camera.finish()
	effects.hide()
	set_physics_process(false)
	sound.reset()
	if audio_enabled():
		sound.channels.dynamite.play()
	if won:
		cue(win_voice,"horn")

func _process(dt: float) -> void:
	if changing:
		return
	message_left -= dt
	if sim.ended:
		finale += dt
		var t := maxf(0,finale-0.65)
		var shake := Vector2(sin(t*71),sin(t*53))*0.20*exp(-t*6.0)
		camera.follow(final_point,dt,false,shake)
		var core: Dictionary = sim.cores[1 if sim.won else 0]
		actors.collapse(finale,core)
		stage.shatter(camera,core,finale)
	else:
		var shake := Vector2(sin(sim.age*79),cos(sim.age*63))*recoil
		recoil *= exp(-dt*12.0)
		camera.follow(sim.hero.p,dt,sim.aim.slot>0,shake)
		# Keep a held keyboard cast aligned to the displayed camera, even
		# during hitstop or a zoom between two physics ticks.
		if sim.aim.slot>=0 and sim.aim.world_cursor:
			update_aim()
		actors.sync(sim,camera,dt)
		stage.arrival(camera,sim.hero.p,jester,1.0-sim.spawn_left/sim.rules.spawn_seconds)
		effects.update(dt)
	ui.queue_redraw()

func _physics_process(dt: float) -> void:
	if changing:
		return
	if hitstop>0:
		hitstop = maxf(0,hitstop-dt)
		return
	sim.step(dt,motion_axis(dt))
	if sim.ended:
		return
	if sim.aim.slot>=0:
		update_aim()
	if pad.basic_held:
		sim.basic()

func motion_axis(_dt: float) -> Vector2:
	return pad.axis()

func update_aim() -> void:
	var pos := pad.last
	sim.aim.update(sim,sim.aim.owner,ground(pos) if sim.aim.world_cursor else pos,
		get_viewport().get_visible_rect().has_point(pos))

func ground(at: Vector2) -> Vector2:
	var ray := camera.project_ray_origin(at)
	var dir := camera.project_ray_normal(at)
	# Intersect the same surface used to place the target and its reticle.
	# Project the ray into XZ as a function of elevation. The terrain
	# lies between -1 and 2 metres. Bisection avoids oscillation on steep
	# banks, while a flat lane or base takes just two samples.
	var slope := Vector2(dir.x,dir.z)/dir.y
	var origin := Vector2(ray.x,ray.z)-slope*ray.y
	var low := -1.0
	var high := 2.0
	var y := Terrain.height(origin)
	for i in 13:
		var p := origin+slope*y
		var delta := Terrain.height(p)-y
		if absf(delta)<0.0001:
			return p
		if delta>0:
			low = y
		else:
			high = y
		y = (low+high)*0.5
	return origin+slope*y

func lock_at(at: Vector2) -> void:
	# A tap can land on the visible body or on its health bar. Prefer
	# the current lock on near ties, but never expand its hit region.
	var closest := INF
	var selected := {}
	var current := int(sim.locked.get("id",-1))
	for u in sim.units:
		if u.team==0 or u.hp<=0 or not sim.visible_enemy(u):
			continue
		var body: Vector2 = ui.project(u.p,1.0)
		var anchor := camera.unproject_position(actors.anchor(u))
		var d := at.distance_to(Geometry2D.get_closest_point_to_segment(at,body,anchor))
		if d>52:
			continue
		if current==u.id:
			d -= 6.0
		if d<closest:
			closest = d
			selected = u
	sim.locked = selected

func zoom_by(delta: int) -> void:
	if not sim.ended:
		camera.preferred = clampf(camera.preferred+delta*2.0,camera.MIN_SIZE,camera.MAX_SIZE)

func leave(restart: bool) -> void:
	if changing:
		return
	changing = true
	pad.clear(sim.aim)
	get_tree().call_deferred("change_scene_to_file", scene_file_path if restart else SELECT)

func command_at(at: Vector2) -> bool:
	if sim.ended:
		if finale>1.85:
			if ui.result_button(true).has_point(at):
				leave(true)
			elif ui.result_button(false).has_point(at):
				leave(false)
		return true
	for i in 4:
		if ui.tool(i).has_point(at):
			match i:
				0: leave(false)
				1: toggle()
				2: zoom_by(1)
				3: zoom_by(-1)
			return true
	return false

func toggle() -> void:
	sim.aim.cancel()
	sim.aim.auto_target = not sim.aim.auto_target
	notice("Auto • ketik sasaran atau seret" if sim.aim.auto_target else "Manual • seret atau guna kursor")

func command_key(e: InputEventKey) -> bool:
	if sim.ended and finale<=1.85:
		return true
	if e.pressed:
		match e.keycode:
			KEY_TAB: leave(false)
			KEY_G: leave(true)
			KEY_ESCAPE: pad.clear(sim.aim)
			KEY_T: toggle()
			KEY_MINUS: zoom_by(1)
			KEY_EQUAL: zoom_by(-1)
			_: return sim.ended
		return true
	return sim.ended

func _input(event: InputEvent) -> void:
	if not changing and is_node_ready():
		pad.handle(event,self)

func _notification(what: int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready():
		pad.clear(sim.aim)

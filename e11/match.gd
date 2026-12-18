extends Node3D
const SELECT = "res://e11/select.tscn"
const SOUND = preload("res://prototype/marisa/sound.gd")
const HUD = preload("res://e11/hud.gd")
@export var jester := false
# Empty by default. Only founder-supplied recordings belong here.
@export var spawn_voice: AudioStream
@export var win_voice: AudioStream
var sim := preload("res://e11/battle.gd").new()
var pad := preload("res://e11/input.gd").new()
var camera := preload("res://e11/camera.gd").new()
var sound := SOUND.new()
var voice := AudioStreamPlayer.new()
var ui = HUD.new()
var final_point := Vector2.ZERO
var finale := 0.0
var changing := false
var message := ""
var message_left := 0.0
var chunks := []
@onready var actors = $Actors

func _ready() -> void:
	var map := preload("res://e11/map.gd").new()
	add_child(map)
	map.build(sim.field)
	add_child(camera)
	add_child(sound)
	add_child(voice)
	actors.setup(jester)
	sim.created.connect(actors.create)
	sim.removed.connect(actors.erase)
	sim.spawned.connect(arrive)
	sim.finished.connect(conclude)
	sim.action.connect(action)
	sim.start(jester)
	var layer := CanvasLayer.new()
	add_child(layer)
	ui.scene = self
	layer.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	actors.sync(sim,camera,0)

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
	pad.clear(sim.aim)
	camera.follow(sim.hero.p,1.0,false)
	cue(spawn_voice,"mark" if jester else "zone")
	if jester:
		actors.marisa.restore()
		actors.marisa.perform(&"SkillCast1",Vector2.RIGHT)

func action(code: String) -> void:
	if sim.ended:
		return
	actors.animate(code,sim.heading)
	var event: String = {"A":"basic","Q":"trap_cast","E":"card_cast","F":"dash","R":"horn",
		"P":"zone","S":"dash","H":"mark","impact":"impact","death":"death"}[code]
	if audio_enabled():
		sound.channels[event].play()
	if code=="death":
		pad.clear(sim.aim)

func conclude(won: bool,point: Vector2) -> void:
	pad.clear(sim.aim)
	final_point = point
	set_physics_process(false)
	sound.reset()
	if audio_enabled():
		sound.channels.dynamite.play()
	if won:
		cue(win_voice,"horn")
	var shape := preload("res://e11/sculpt.gd")
	for i in 20:
		var piece = shape.new()
		var tint := Color("ff6973") if won else Color("67d4ff")
		piece.prism(Vector3.ZERO,0.15+0.08*(i%4),0.03,0.7,Color("ffd688") if i%3==0 else tint,4)
		piece.finish()
		add_child(piece)
		piece.position = Vector3(point.x,1.8,point.y)
		chunks.append(piece)

func _process(dt: float) -> void:
	if changing:
		return
	message_left -= dt
	if sim.ended:
		finale += dt
		var t := maxf(0,finale-0.4)
		camera.preferred = 15
		var shake := Vector2(sin(t*71),cos(t*53))*0.17*maxf(0,1-t*1.4)
		camera.follow(final_point,dt,false,shake)
		var core: Dictionary = sim.cores[1 if sim.won else 0]
		actors.actors[core.id].visible = finale<0.4
		for i in chunks.size():
			var part: Node3D = chunks[i]
			var v := Vector2.from_angle(i*2.4)*t*(2+i%5)
			part.visible = t>0 and t<1.6
			part.position = Vector3(final_point.x+v.x,1.8+(5+i%4)*t-8*t*t,final_point.y+v.y)
			part.rotation = Vector3(t*5,i+t*8,t*6)
	else:
		camera.follow(sim.hero.p,dt,sim.aim.slot>0)
		actors.sync(sim,camera,dt)
	ui.queue_redraw()

func _physics_process(dt: float) -> void:
	if changing:
		return
	sim.step(dt,pad.axis())
	if sim.ended:
		return
	if sim.aim.slot>=0:
		var pos := pad.last
		sim.aim.update(sim,sim.aim.owner,ground(pos) if sim.aim.world_cursor else pos,
			Rect2(Vector2.ZERO,get_viewport().get_visible_rect().size).has_point(pos))
	if pad.basic_held:
		sim.basic()

func ground(at: Vector2) -> Vector2:
	var ray := camera.project_ray_origin(at)
	var dir := camera.project_ray_normal(at)
	var point := ray-dir*(ray.y/dir.y)
	return Vector2(point.x,point.z)

func lock_at(at: Vector2) -> void:
	var closest := 52.0
	sim.locked = {}
	for u in sim.units:
		if u.team==0 or u.hp<=0:
			continue
		var d: float = ui.project(u.p,1.0).distance_to(at)
		if d<closest:
			closest = d
			sim.locked = u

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

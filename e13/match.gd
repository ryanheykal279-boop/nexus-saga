extends "res://e12/match.gd"
## The battlefield, combat, VFX and finale stay in E12.
const Prefs = preload("res://e13/prefs.gd")
const Locale = preload("res://e12/ui/locale.gd")
const SHELL := "res://e13/main.tscn"
var drive := Vector2.ZERO
var overlay
var deaths := 0

func _ready() -> void:
	pad = preload("res://e13/combat/input.gd").new()
	# Replace only the two unattached view objects made by the base script.
	ui.free()
	ui = preload("res://e13/hud.gd").new()
	camera.free()
	camera = preload("res://e13/combat/camera.gd").new()
	super()
	sim.aim.auto_target = Prefs.auto_aim
	apply_graphics()
	if jester:
		preload("res://e14/render/costume.gd").apply(actors.marisa)

func motion_axis(dt: float) -> Vector2:
	# Physics-time ramp. No inertia across a dash, interruption or spawn.
	var input := pad.axis()
	if not sim.can_act() or (input.is_zero_approx() and sim.aim.slot>=0):
		drive = Vector2.ZERO
	else:
		# Snap the old component away on a reversal. This avoids one or
		# two frames of running towards danger before turning to escape.
		if drive.dot(input)<0:
			drive = Vector2.ZERO
		var rate := 24.0 if drive.length_squared()>input.length_squared() else 16.0
		drive = drive.move_toward(input,rate*dt)
	actors.stride = drive.length()
	return drive

func arrive() -> void:
	drive = Vector2.ZERO
	super()

func action(code: String) -> void:
	# Never let a braking tail move the origin of a stationary cast.
	if code in ["death","F","S"] or (code!="impact" and pad.axis().is_zero_approx()):
		drive = Vector2.ZERO
	if code=="death":
		deaths += 1
	super(code)

func conclude(won: bool,point: Vector2) -> void:
	super(won,point)
	Prefs.record(won,int(jester))

func leave(restart: bool) -> void:
	navigate("replay" if restart else "select")

func navigate(route: String) -> void:
	if changing:
		return
	changing = true
	pad.clear(sim.aim)
	get_tree().paused = false
	var path := scene_file_path
	if route!="replay":
		Prefs.entry = route
		path = SHELL
	get_tree().call_deferred("change_scene_to_file",path)

func pause_game(on: bool) -> void:
	if changing or sim.ended or overlay:
		return
	drive = Vector2.ZERO
	pad.clear(sim.aim)
	get_tree().paused = on
	ui.queue_redraw()

func settings() -> void:
	if overlay or changing or sim.ended:
		return
	pause_game(true)
	overlay = load(SHELL).instantiate()
	overlay.overlay_mode = true
	overlay.process_mode = PROCESS_MODE_ALWAYS
	overlay.closed.connect(close_settings)
	ui.get_parent().add_child(overlay)

func apply_graphics() -> void:
	Prefs.apply(get_viewport())
	map.apply_quality(Prefs.detail,Prefs.shadows,Prefs.textures)
	wild.apply_quality(Prefs.detail,Prefs.shadows,Prefs.textures)
	effects.apply_quality(Prefs.vfx)

func close_settings() -> void:
	# Apply expensive geometry/atlas changes once per visit, while paused.
	apply_graphics()
	overlay.queue_free()
	overlay = null
	ui.queue_redraw()

func menu_choice(id: String) -> void:
	match id:
		"resume": pause_game(false)
		"settings": settings()
		"menu": leave(false)
		"main","replay": navigate(id)

func command_at(at: Vector2) -> bool:
	if sim.ended:
		if finale>1.85:
			if ui.main_button().has_point(at):
				navigate("main")
			else:
				super(at)
		return true
	for i in 5:
		if ui.tool(i).has_point(at):
			ui.flash_tool(i)
			match i:
				0: pause_game(true)
				1: toggle()
				2: zoom_by(1)
				3: zoom_by(-1)
				4: settings()
			return true
	return ui.map_box().has_point(at) or ui.vitals_box().has_point(at)

func command_key(e: InputEventKey) -> bool:
	if e.pressed:
		if e.keycode==KEY_L:
			Locale.cycle()
			Prefs.save()
			return true
		if not sim.ended:
			match e.keycode:
				KEY_P: pause_game(true)
				KEY_ESCAPE:
					if sim.aim.slot>=0:
						sim.aim.cancel()
					elif pad.basic_held:
						pad.clear(sim.aim)
					else:
						pause_game(true)
				KEY_C: settings()
				_: return super(e)
			return true
		if e.keycode==KEY_ESCAPE and finale>1.85:
			navigate("main")
			return true
	return super(e)

func zoom_by(delta: int) -> void:
	super(delta)
	if not sim.ended:
		ui.zoom_left = 1.3

func _notification(what: int) -> void:
	if not is_node_ready() or changing or sim.ended:
		return
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT or what==NOTIFICATION_APPLICATION_PAUSED:
		pause_game(true)
	elif what==NOTIFICATION_WM_GO_BACK_REQUEST and not overlay:
		pause_game(not get_tree().paused)

func _exit_tree() -> void:
	if get_tree().paused:
		get_tree().paused = false

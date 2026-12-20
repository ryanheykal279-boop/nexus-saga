extends SceneTree
## Standalone headless checks plus one 12-triangle calibration with a renderer.
const Monitor := preload("res://e14/monitor.gd")
const Prefs = preload("res://e13/prefs.gd")
const Safe = preload("res://e13/safe.gd")
const Words = preload("res://e12/ui/locale.gd")
var failures := 0
var meter: Monitor
class BattleProbe extends Node3D:
	var sim := {}
	var overlay

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
	print("PASS " if condition else "FAIL ",label)

func box() -> Rect2:
	return Rect2(meter.panel.position,meter.panel.size * meter.panel.scale)

func run() -> void:
	for node in root.get_children():
		if node is Monitor:
			meter = node
	if not meter:
		meter = Monitor.new()
		root.add_child(meter)
	await process_frame
	check(not meter.visible, "Off by default")
	Prefs.diagnostics = true
	await process_frame
	await process_frame
	check(meter.visible and meter.panel.mouse_filter == Control.MOUSE_FILTER_IGNORE,
		"Toggling on renders a noninteractive layer")
	meter._reset(1)
	meter._sample(250000,15)
	meter._sample(500000,15)
	check(meter.current_fps==30 and meter.average_fps==40 and is_equal_approx(meter.frame_ms,1000./30),
		"Unequal time buckets use total frames / total wall time")
	for i in Monitor.BUCKETS:
		meter._sample(250000,15)
	check(meter.average_fps==60,"Outdated buckets expire")
	meter._reset(Time.get_ticks_usec())
	Words.language = 1
	Prefs.set_preset(3)
	check(meter.preset_name()=="Ultra","Preset follows settings")
	Prefs.shadows = 1
	check(meter.preset_name()=="Ultra+","Override indicated")
	var arena := BattleProbe.new()
	root.add_child(arena)
	current_scene = arena
	var cam := Camera3D.new()
	arena.add_child(cam)
	var cube := MeshInstance3D.new()
	cube.mesh = BoxMesh.new()
	cube.position.z = -3
	arena.add_child(cube)
	if DisplayServer.get_name() != "headless":
		for i in 4:
			await RenderingServer.frame_post_draw
		meter._read()
		print("RENDER cube triangles=",meter.triangles," draws=",meter.calls," heap_bytes=",meter.heap_bytes)
		check(meter.calls>0 and meter.triangles==12,"3D triangle-list calibration excludes canvas")
	else:
		meter._read()
		check(meter._value(0)=="—","Counter unavailable has distinct display")
	Safe.simulated = Vector4(64,24,16,32)
	root.size = Vector2i(800,450)
	await process_frame
	await process_frame
	var usable := Rect2(Vector2(64,24),root.get_visible_rect().size-Vector2(80,56))
	meter._read()
	check(usable.encloses(box()) and box().position.y>usable.position.y+270 and box().end.y<usable.end.y-246,
		"Card fits between vitals and joystick in small safe area")
	paused = true
	arena.overlay = Control.new()
	arena.add_child(arena.overlay)
	meter._read()
	check(usable.encloses(box()) and box().end.y<=usable.position.y+27,"Safe ribbon while settings cover match")
	Prefs.diagnostics=false
	await process_frame
	await process_frame
	check(not meter.visible and meter._at==0,"Pause accepts off and retires clock")
	Prefs.diagnostics=true
	await process_frame
	await process_frame
	check(meter.visible and meter._sum_frames<5,"Re-enable resets history during pause")
	paused = false
	Safe.simulated = Vector4.ZERO
	unload_current_scene()
	await process_frame
	await process_frame
	meter._read()
	check(meter.panel.size==Monitor.RIBBON,"No dangling scene dependency")
	print("E14 MONITOR PASS" if not failures else "E14 MONITOR FAIL")
	quit(int(failures>0))

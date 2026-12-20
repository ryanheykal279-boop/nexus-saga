extends CanvasLayer
## Optional per-device diagnostics. Read only when enabled, never own input.
const Prefs = preload("res://e13/prefs.gd")
const Safe = preload("res://e13/safe.gd")
const Words = preload("res://e12/ui/locale.gd")
const FontFace = preload("res://e13/fonts/Sans.otf")
const LEVELS := [
	["Rendah", "Sederhana", "Tinggi", "Ultra"],
	["Low", "Medium", "High", "Ultra"],
	["低", "中", "高", "最高"]
]
const AVERAGE := ["Pur.", "Avg", "平均"]
const GOLD := Color("f1ca83")
const CYAN := Color("63e7f5")
const PEARL := Color("fff6e4")
const SAMPLE_US := 250000
const BUCKETS := 20
const CARD := Vector2(257,108)
const RIBBON := Vector2(862,26)
var panel := Control.new()
var _ticks := PackedInt64Array()
var _frames := PackedInt32Array()
var _index := 0
var _sum_ticks := 0
var _sum_frames := 0
var _at := 0
var _n := 0
var _compact := false
var current_fps := 0.0
var average_fps := 0.0
var frame_ms := 0.0
var calls := 0
var triangles := 0
var heap_bytes := 0

func _ready() -> void:
	layer = 86
	process_mode = PROCESS_MODE_ALWAYS
	panel.name = "Statistics"
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.draw.connect(_draw_overlay)
	add_child(panel)
	_ticks.resize(BUCKETS)
	_frames.resize(BUCKETS)
	hide()
	get_viewport().size_changed.connect(_layout)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED or what == NOTIFICATION_APPLICATION_PAUSED:
		_at = 0

func _reset(now: int) -> void:
	_at = now
	_ticks.fill(0)
	_frames.fill(0)
	_sum_ticks = 0
	_sum_frames = 0
	_index = 0
	_n = 0
	current_fps = 0
	average_fps = 0
	frame_ms = 0

func _process(_delta: float) -> void:
	if not Prefs.diagnostics:
		if visible:
			hide()
			_at = 0
		return
	var now := Time.get_ticks_usec()
	if not visible or not _at:
		_reset(now)
		show()
		_read()
		return
	_n += 1
	if now - _at >= SAMPLE_US:
		_sample(now - _at, _n)
		_at = now
		_n = 0
		_read()

func _sample(elapsed_us: int, frames: int) -> void:
	_sum_ticks += elapsed_us - _ticks[_index]
	_sum_frames += frames - _frames[_index]
	_ticks[_index] = elapsed_us
	_frames[_index] = frames
	_index = (_index + 1) % BUCKETS
	current_fps = frames * 1000000.0 / elapsed_us
	average_fps = _sum_frames * 1000000.0 / _sum_ticks
	frame_ms = elapsed_us / (1000.0 * frames)

func _read() -> void:
	# Exclude canvas and shadow passes. The shipped 3D batches are triangle lists.
	# No mesh readbacks, node walks or retained scene references.
	triangles = get_viewport().get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,
		Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
	var scene := get_tree().current_scene
	if scene:
		var stage = scene.get("stage")
		if stage is Node:
			var preview = stage.get("viewport")
			if preview is SubViewport and preview.render_target_update_mode != SubViewport.UPDATE_DISABLED:
				triangles += preview.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,
					Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
	calls = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	heap_bytes = int(Performance.get_monitor(Performance.MEMORY_STATIC))
	_layout()
	panel.queue_redraw()

func _layout() -> void:
	if not visible:
		return
	var safe := Safe.insets(get_viewport())
	var area := get_viewport().get_visible_rect().size - Vector2(safe.x + safe.z, safe.y + safe.w)
	var origin := Vector2(safe.x,safe.y)
	var scene := get_tree().current_scene
	_compact = scene != null and scene.get("sim") != null and scene.get("overlay") == null
	if _compact:
		# Between the buff badge under the minimap and the joystick.
		panel.size = CARD
		var room := maxf(1, area.y - 306 - 265)
		panel.scale = Vector2.ONE * clampf(minf(room / CARD.y, (area.x - 20) / CARD.x), 0.001, 1.0)
		panel.position = origin + Vector2(14, minf(306, maxf(area.y-panel.size.y*panel.scale.y,0)))
	else:
		panel.size = RIBBON
		var k := maxf(0.001, minf(1.0, minf(area.x / 1280.0, area.y / 720.0)))
		panel.scale = Vector2.ONE * k
		panel.position = origin + Vector2((area.x - panel.size.x * k) * 0.5,0)

func preset_name() -> String:
	return LEVELS[Words.language][Prefs.preset] + ("+" if Prefs.customized() else "")

func _value(n: int) -> String:
	return str(n) if n > 0 else "—"

func _rate(value: float) -> String:
	return "%.1f" % value if value > 0 else "—"

func _draw_overlay() -> void:
	var size := panel.size
	panel.draw_rect(Rect2(Vector2.ZERO,size), Color("050e20ed"))
	panel.draw_rect(Rect2(0,0,3,size.y), CYAN)
	panel.draw_rect(Rect2(3,size.y-1,size.x-3,1), Color("42647c"))
	var labels := [preset_name(), _rate(current_fps)+" FPS", AVERAGE[Words.language]+" "+_rate(average_fps),
		_rate(frame_ms)+" ms", "DC "+_value(calls), "△~ "+_value(triangles),
		"MEM "+_rate(heap_bytes/1048576.0)+" MiB"]
	for i in labels.size():
		var at := Vector2([14,140,254,382,490,588,716][i],19)
		var align := HORIZONTAL_ALIGNMENT_LEFT
		var span := -1.0
		if _compact:
			at = Vector2(13,21+25*floori(i/2.0))
			if i%2:
				align = HORIZONTAL_ALIGNMENT_RIGHT
				span = size.x-26
		var color := GOLD if i==0 else (CYAN if i==1 else PEARL)
		panel.draw_string(FontFace,at,labels[i],align,span,17,color)

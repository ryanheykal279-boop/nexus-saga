extends RefCounted
## Retain the E13 storage path so Android upgrades keep language, records and access settings.
const Words = preload("res://e12/ui/locale.gd")
const FILE := "user://nexus_e13.json"
# Bilinear scaling affects 3D only. Keep the HUD, text and touch coordinates native.
const SCALES := [0.65, 0.8, 0.9, 1.0]
const PRESETS := [
	{scale=0, fps=30, aa=Viewport.MSAA_DISABLED},
	{scale=1, fps=60, aa=Viewport.MSAA_DISABLED},
	{scale=3, fps=60, aa=Viewport.MSAA_2X},
	{scale=3, fps=60, aa=Viewport.MSAA_4X},
]
static var preset := 2
static var resolution := 1.0
static var shadows := 2
static var textures := 2
static var detail := 2
static var vfx := 2
static var diagnostics := false
static var entry := "splash"
static var auto_aim := true
static var hero := 0
static var reduced := false
static var msaa := Viewport.MSAA_2X
static var fps := 60
static var volume := 100
static var muted := false
static var played := [0, 0]
static var matches := 0
static var wins := 0
static var saved := true

static func _number(value: Variant, fallback: int, maximum: int) -> int:
	if typeof(value) in [TYPE_INT, TYPE_FLOAT] and value >= 0 and value <= maximum and value == floor(value):
		return int(value)
	return fallback

static func set_preset(level: int) -> void:
	if level < 0 or level >= PRESETS.size():
		return
	preset = level
	resolution = SCALES[PRESETS[level].scale]
	fps = PRESETS[level].fps
	msaa = PRESETS[level].aa
	shadows = level
	textures = level
	detail = level
	vfx = level

static func customized() -> bool:
	var base: Dictionary = PRESETS[preset]
	return not (is_equal_approx(resolution, SCALES[base.scale]) and fps == base.fps
		and msaa == base.aa and shadows == preset and textures == preset and detail == preset and vfx == preset)

static func load_settings() -> void:
	var data := {}
	if FileAccess.file_exists(FILE):
		var file := FileAccess.open(FILE, FileAccess.READ)
		var json := JSON.new()
		if file and file.get_length() < 16384 and json.parse(file.get_as_text()) == OK and json.data is Dictionary:
			data = json.data
	saved = true
	hero = _number(data.get("hero"), 0, 1)
	Words.language = _number(data.get("language"), 0, 2)
	reduced = data.get("reduced") is bool and data.reduced
	muted = data.get("muted") is bool and data.muted
	set_preset(_number(data.get("preset"), 2, 3))
	var scale_index := _number(data.get("scale"), PRESETS[preset].scale, SCALES.size()-1)
	resolution = SCALES[scale_index]
	shadows = _number(data.get("shadows"), preset, 3)
	textures = _number(data.get("textures"), preset, 3)
	detail = _number(data.get("detail"), preset, 3)
	vfx = _number(data.get("vfx"), preset, 3)
	diagnostics = data.get("diagnostics") is bool and data.diagnostics
	msaa = _number(data.get("msaa"), msaa, 2) as Viewport.MSAA
	var cap := _number(data.get("fps"), fps, 60)
	if cap == 30 or cap == 60:
		fps = cap
	volume = _number(data.get("volume"), 100, 100)
	played = [_number(data.get("hana"), 0, 1000000000), _number(data.get("marisa"), 0, 1000000000)]
	matches = played[0] + played[1]
	wins = _number(data.get("wins"), 0, matches)

static func save() -> void:
	# Stage on the same filesystem so an interrupted write leaves the last good file.
	saved = false
	var file := FileAccess.open(FILE + ".tmp", FileAccess.WRITE)
	if file == null:
		return
	var ok := file.store_string(JSON.stringify({
		"language": Words.language, "hero": hero, "reduced": reduced,
		"preset": preset, "scale": SCALES.find(resolution), "shadows": shadows,
		"textures": textures, "detail": detail, "vfx": vfx, "diagnostics": diagnostics,
		"msaa": msaa, "fps": fps, "volume": volume, "muted": muted,
		"hana": played[0], "marisa": played[1], "wins": wins
	}))
	file.flush()
	ok = ok and file.get_error() == OK
	file.close()
	if ok:
		var path := ProjectSettings.globalize_path(FILE)
		saved = DirAccess.rename_absolute(path + ".tmp", path) == OK

static func apply(viewport: Viewport) -> void:
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	viewport.scaling_3d_scale = resolution
	viewport.msaa_3d = msaa
	Engine.max_fps = fps
	# All current effects play through Master. Zero is silence even when unmuted.
	AudioServer.set_bus_volume_db(0, linear_to_db(maxi(volume, 1) * 0.01))
	AudioServer.set_bus_mute(0, muted or volume == 0)

static func record(won: bool, index: int) -> void:
	if index not in [0, 1]:
		return
	played[index] += 1
	matches += 1
	wins += int(won)
	save()

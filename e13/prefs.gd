extends RefCounted
## Per-device E13 preferences and completed matches. Navigation lasts one session.
const Words = preload("res://e12/ui/locale.gd")
const FILE := "user://nexus_e13.json"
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
	msaa = Viewport.MSAA_DISABLED if _number(data.get("msaa"), 1, 1) == 0 else Viewport.MSAA_2X
	fps = 30 if _number(data.get("fps"), 60, 60) == 30 else 60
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

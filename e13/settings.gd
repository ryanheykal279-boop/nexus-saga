extends "res://e13/ui.gd"
## The same pages are available in the front end and over a paused match.
const Prefs = preload("res://e13/prefs.gd")
const GameLocale = preload("res://e12/ui/locale.gd")
const LANGUAGE_NAMES := ["Bahasa Melayu", "English", "日本語"]
const CUE := preload("res://prototype/marisa/sfx/mark.wav")
var sample: AudioStreamPlayer

func act(id: String) -> void:
	match id:
		"graphics", "language", "audio":
			app.go(id)
			return
		"hero0", "hero1":
			app.choose(int(id.right(1)))
			queue_redraw()
			return
		"lang0", "lang1", "lang2": GameLocale.language = int(id.right(1))
		"msaa0": Prefs.msaa = Viewport.MSAA_DISABLED
		"msaa1": Prefs.msaa = Viewport.MSAA_2X
		"cap30", "cap60": Prefs.fps = int(id.right(2))
		"motion0", "motion1": Prefs.reduced = id == "motion1"
		"quieter", "louder":
			Prefs.volume = clampi(Prefs.volume + (10 if id == "louder" else -10), 0, 100)
			Prefs.muted = false
		"mute": Prefs.muted = not Prefs.muted
		"sample":
			if not silent():
				if sample == null:
					sample = AudioStreamPlayer.new()
					sample.process_mode = Node.PROCESS_MODE_ALWAYS
					sample.stream = CUE
					sample.volume_db = -17
					add_child(sample)
				sample.play()
			return
		_:
			super.act(id)
			return
	Prefs.apply(get_viewport())
	Prefs.save()
	queue_redraw()

func silent() -> bool:
	return Prefs.muted or Prefs.volume == 0

func paint() -> void:
	var origin := (size - Vector2(1280, 720)) * 0.5
	var titles := {
		"settings": l("Tetapan", "Settings", "設定"),
		"language": l("Bahasa", "Language", "言語"),
		"graphics": l("Grafik", "Graphics", "グラフィック"),
		"audio": l("Audio", "Audio", "サウンド"),
		"profile": l("Profil", "Profile", "プロフィール"),
	}
	var subtitle := l("Disimpan pada peranti ini", "Saved on this device", "この端末に保存")
	if app.route == "profile":
		subtitle = l("Rekod perlawanan tempatan", "Local match record", "この端末の戦績")
	if not Prefs.saved:
		subtitle = l("Gagal menyimpan perubahan", "Could not save changes", "変更を保存できませんでした")
	head(titles[app.route], subtitle)
	if app.route == "profile":
		profile(origin)
		return
	var center := origin + Vector2(278, 372)
	var start := origin + Vector2(500, 177)
	match app.route:
		"settings":
			seal(center, "gear", "NEXUS SAGA")
			var info := str(Prefs.fps) + " FPS  ·  " + ("MSAA 2×" if Prefs.msaa else "MSAA " + off())
			section(start, "graphics", "eye", titles.graphics, info)
			section(start + Vector2(0, 154), "audio", "sound", titles.audio, sound_level())
			section(start + Vector2(0, 308), "language", "globe", titles.language, LANGUAGE_NAMES[GameLocale.language])
		"language":
			seal(center, "globe", LANGUAGE_NAMES[GameLocale.language])
			var names := [l("Melayu", "Malay", "マレー語"), l("Inggeris", "English", "英語"), l("Jepun", "Japanese", "日本語")]
			for index in 3:
				section(start + Vector2(0, 154 * index), "lang" + str(index), ["MS", "EN", "JA"][index],
					LANGUAGE_NAMES[index], names[index] if index != GameLocale.language else l("Dipilih", "Selected", "選択中"), index == GameLocale.language)
		"graphics":
			seal(center, "eye", str(Prefs.fps) + " FPS")
			graphics(start)
		"audio":
			seal(center, "sound", sound_level())
			audio(start)

func off() -> String:
	return l("Mati", "Off", "オフ")

func sound_level() -> String:
	return l("Senyap", "Muted", "消音") if Prefs.muted else str(Prefs.volume) + "%"

func seal(p: Vector2, glyph: String, caption: String) -> void:
	glow(p, 248, Color(CYAN, 0.21))
	draw_circle(p, 145, Color(NIGHT, 0.67))
	for radius in [77, 83, 124, 144, 150]:
		draw_arc(p, radius, 0, TAU, 160, Color(GOLD if radius == 144 else CYAN, 0.46), 1.2, true)
	for i in 72:
		var angle := i * TAU / 72
		var direction := Vector2.from_angle(angle)
		line(p + direction * 129, p + direction * (141 if i % 3 == 0 else 134), Color(GOLD, 0.7), 1.5)
		if i % 9 == 0:
			line(p + direction * 86, p + Vector2.from_angle(angle + PI / 4) * 122, Color(CYAN, 0.45))
			line(p + direction * 86, p + Vector2.from_angle(angle - PI / 4) * 122, Color(CYAN, 0.45))
			star(p + direction * 149, 18 if i % 18 == 0 else 9)
			star(p + direction * 105, 6, CYAN)
	icon(glyph, p, 42, GOLD)
	tx(caption, p + Vector2(0, 212), 27, WHITE, 1, true, 355)

func section(at: Vector2, id: String, glyph: String, title: String, value: String, selected := false) -> void:
	var r := Rect2(at, Vector2(678, 126))
	var ink := CYAN if selected else GOLD
	var lit := selected or hot(id)
	hit(id, r)
	panel(r, Color("16354bea") if lit else Color("091930ea"), ink if lit else Color("45617d"), 14)
	var p := at + Vector2(72, 63)
	draw_arc(p, 34, 0, TAU, 64, Color(ink, 0.4), 1.5, true)
	if glyph in ["MS", "EN", "JA"]:
		tx(glyph, p, 22, ink, 1, true)
	else:
		icon(glyph, p, 18, ink)
	tx(title, at + Vector2(138, 44), 27, WHITE, 0, true, 430)
	tx(value, at + Vector2(138, 85), 19, CYAN if selected else MUTED, 0, false, 430)
	if app.route == "language":
		draw_arc(at + Vector2(619, 63), 20, 0, TAU, 48, ink if lit else MUTED, 1.5, true)
		if selected:
			icon("check", at + Vector2(619, 63), 12, CYAN)
	else:
		icon("right", at + Vector2(619, 63), 13, ink)

func graphics(at: Vector2) -> void:
	var rows := [
		[l("Had kadar bingkai", "Frame rate limit", "フレームレート上限"),
			l("30 FPS menjimatkan bateri.", "30 FPS uses less power.", "30 FPSで消費電力を抑える。"),
			"cap30", "30 FPS", "cap60", "60 FPS", Prefs.fps == 60],
		["MSAA", l("Licinkan tepi objek 3D.", "Smooth 3D edges.", "3Dの輪郭を滑らかにする。"),
			"msaa0", off(), "msaa1", "2×", Prefs.msaa == Viewport.MSAA_2X],
		[l("Kurangkan gerakan", "Reduce motion", "動きを減らす"),
			l("Hadkan gerakan kamera.", "Limit camera motion.", "カメラの動きを抑える。"),
			"motion0", off(), "motion1", l("Hidup", "On", "オン"), Prefs.reduced],
	]
	for i in rows.size():
		var p := at + Vector2(0, i * 154)
		var row: Array = rows[i]
		panel(Rect2(p, Vector2(678, 126)))
		tx(row[0], p + Vector2(30, 45), 24, WHITE, 0, false, 315)
		tx(row[1], p + Vector2(30, 84), 18, MUTED, 0, false, 315)
		btn(row[2], Rect2(p + Vector2(358, 32), Vector2(140, 62)), row[3], "normal" if row[6] else "active")
		btn(row[4], Rect2(p + Vector2(510, 32), Vector2(140, 62)), row[5], "active" if row[6] else "normal")

func audio(at: Vector2) -> void:
	panel(Rect2(at, Vector2(678, 434)))
	tx(l("Kesan bunyi", "Sound effects", "効果音"), at + Vector2(44, 57), 28, WHITE, 0, true)
	tx(str(Prefs.volume) + "%", at + Vector2(634, 57), 28, CYAN, 2)
	btn("quieter", Rect2(at + Vector2(44, 112), Vector2(74, 70)), "", "normal", "minus")
	btn("louder", Rect2(at + Vector2(560, 112), Vector2(74, 70)), "", "normal", "plus")
	for i in 10:
		var color := Color("36526b")
		if i * 10 < Prefs.volume:
			color = MUTED if Prefs.muted else CYAN
		draw_rect(Rect2(at + Vector2(146 + 39 * i, 132), Vector2(34, 30)), color)
	line(at + Vector2(44, 230), at + Vector2(634, 230), Color(GOLD, 0.35))
	var mute := l("Bunyikan", "Unmute", "消音解除") if Prefs.muted else l("Senyap", "Mute", "消音")
	btn("mute", Rect2(at + Vector2(44, 297), Vector2(245, 72)), mute, "active" if Prefs.muted else "normal")
	btn("sample", Rect2(at + Vector2(309, 297), Vector2(325, 72)),
		l("Uji bunyi", "Test sound", "試聴"), "disabled" if silent() else "gold", "play")

func profile(o: Vector2) -> void:
	var center := o + Vector2(311, 396)
	app.preview(center, 486)
	var pos := o + Vector2(559, 167)
	panel(Rect2(pos, Vector2(638, 462)))
	tx(l("Rekod arena", "Arena record", "アリーナ戦績"), pos + Vector2(38, 49), 29, GOLD, 0, true)
	var ratio := "—" if Prefs.matches == 0 else "%.0f%%" % (100.0 * Prefs.wins / Prefs.matches)
	var values := [str(Prefs.matches), str(Prefs.wins), ratio]
	var captions := [l("Perlawanan", "Matches", "試合数"), l("Menang", "Wins", "勝利数"), l("Kadar menang", "Win rate", "勝率")]
	for i in 3:
		var p := pos + Vector2(119 + i * 200, 129)
		tx(values[i], p, 40, WHITE, 1, true, 180)
		tx(captions[i], p + Vector2(0, 50), 19, MUTED, 1, false, 180)
		if i < 2:
			line(p + Vector2(100, -18), p + Vector2(100, 52), Color(MUTED, 0.33))
	line(pos + Vector2(38, 226), pos + Vector2(600, 226), Color(GOLD, 0.4))
	tx(l("Hero pilihan", "Preferred hero", "お気に入りのヒーロー"), pos + Vector2(38, 272), 23)
	for i in 2:
		var p := pos + Vector2(38 + i * 290, 309)
		var character := GameLocale.get_text("hana" if i == 0 else "marisa")
		btn("hero" + str(i), Rect2(p, Vector2(272, 68)), character,
			"active" if app.hero == i else "normal", "check" if app.hero == i else "")
		tx(l("%d perlawanan", "Matches  ·  %d", "%d 試合") % Prefs.played[i], p + Vector2(136, 103), 18, MUTED, 1)

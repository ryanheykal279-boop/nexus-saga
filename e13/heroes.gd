extends "res://e13/ui.gd"
## Hero browser, pre-match selection and costume viewer. The match owns its kit.
const Aim = preload("res://e12/targeting.gd")
const SIGILS := {
	"A": preload("res://e12/ui/mask.svg"), "Q": preload("res://e12/ui/crown.svg"),
	"E": preload("res://e12/ui/cards.svg"), "F": preload("res://e12/ui/mirror.svg"),
	"R": preload("res://e12/ui/horn.svg"), "P": preload("res://e12/ui/pulse.svg"),
	"S": preload("res://e12/ui/step.svg"), "H": preload("res://e12/ui/restore.svg"),
	"tide": preload("res://e12/ui/tide.svg")
}
const TINT := {
	"A": Color("bc5f36"), "Q": Color("9b256c"), "E": Color("bb334c"),
	"F": Color("7442ce"), "R": Color("ab2853"), "P": Color("2467cc"),
	"S": Color("175291"), "H": Color("119e8c"), "tide": Color("137caa")
}
const SKILL_NAMES := {
	"A": ["Serangan asas", "Basic attack", "通常攻撃"],
	"P": ["Denyut", "Pulse", "波動"],
	"S": ["Langkah", "Step", "瞬歩"],
	"H": ["Pulih", "Restore", "回復"],
	"Q": ["Perangkap Tersembunyi", "Hidden Trap", "隠し罠"],
	"E": ["Dinamit Berpecah", "Splitting Dynamite", "炸裂弾"],
	"F": ["Muslihat Cermin", "Mirror Feint", "鏡の分身"],
	"R": ["Tanduk Malapetaka", "Horn of Catastrophe", "破滅の角笛"],
	"marks": ["Topeng Dusta", "Masquerade of Lies", "欺きの仮面舞踏会"]
}
const DESCRIPTIONS := {
	"P": [
		"Lepaskan denyut air ke sasaran. Semua musuh dalam radius 2.8 m menerima 400 kerosakan.",
		"Send a pulse of water to the target point. It deals 400 damage to all enemies within 2.8 m.",
		"狙った地点に水の波動を放ち、半径2.8 m以内の敵全員に400ダメージを与える。"],
	"S": [
		"Meluru sehingga 3.8 m dalam 0.2 saat. Hana berhenti di hadapan halangan.",
		"Dash up to 3.8 m in 0.2 seconds. Hana stops short of obstacles.",
		"0.2秒で最大3.8 m移動する。障害物の手前で止まる。"],
	"H": [
		"Pulihkan sehingga 310 HP sendiri. Hanya boleh digunakan apabila HP berkurang.",
		"Recover up to 310 HP. Only available when Hana is below full health.",
		"自分のHPを最大310回復する。HPが満タンの時は使用できない。"],
	"Q": [
		"Pasang hingga dua perangkap. Setiap satu bertahan 10 saat. Setiap letupan memberi 300 kerosakan dan satu tanda. Musuh pening selama 1.2 saat.",
		"Set up to two traps for 10 seconds each. A blast deals 300 damage, adds one mark and stuns enemies for 1.2 seconds.",
		"10秒間持続する罠を最大2個設置する。爆発で300ダメージと印1個を与え、1.2秒間スタンさせる。"],
	"E": [
		"Lontar tiga kad. Ketiga-tiganya meletup bersama di tempat sasaran untuk 400 kerosakan dan satu tanda.",
		"Throw three cards. They explode together at the target point, dealing 400 damage and applying one mark.",
		"3枚のカードを投げ、狙った地点で同時に爆発させる。400ダメージと印1個を与える。"],
	"F": [
		"Meluru dan tinggalkan klon sebagai umpan. Selepas 4 saat atau apabila musnah, klon meletup untuk 300 kerosakan dan mengikat musuh yang ada dua tanda atau lebih.",
		"Dash and leave a decoy. After 4 seconds or on defeat, it explodes for 300 damage and roots foes with two or more marks.",
		"突進しておとりの分身を残す。4秒後か撃破時に爆発し、300ダメージを与え、印が2個以上の敵を拘束する。"],
	"R": [
		"Selepas 0.55 saat, beri 900 kerosakan dan dua tanda. Musuh terangkat selama 1.5 saat. Zon karnival memperlahankan musuh selama 4 saat.",
		"After 0.55 seconds, deal 900 damage and apply two marks. Enemies fly up for 1.5 seconds. The carnival zone slows them for 4 seconds.",
		"0.55秒後に900ダメージと印2個を与え、敵を1.5秒間打ち上げる。4秒間、領域内の敵の移動速度が低下する。"],
	"marks": [
		"Dua tanda memperlahankan musuh sebanyak 15%. Tiga tanda memperlahankan mereka sebanyak 30%, mendedahkan mereka selama 2 saat dan menambah 15% kerosakan Marisa.",
		"Two marks slow enemies by 15%. Three slow them by 30%, reveal them for 2 seconds and increase Marisa’s damage against them by 15%.",
		"印が2個で15%減速。3個で30%減速し、2秒間位置が判明する。印が3個の敵へのマリサのダメージが15%増加する。"]
}
# Role and difficulty describe this playable kit. Unspecified origin stays unset.
const PROFILES := [
	{name_key="hana", title_key="tiger", role=1, universe=1, difficulty=1, unlocked=true},
	{name_key="marisa", title_key="trickster", role=2, universe=2, difficulty=3, unlocked=true}
]
const Lexicon = preload("res://e12/ui/locale.gd")
const MINT := Color("71ecbd")
const PASSIVE := ["Pasif","Passive","パッシブ"]
static var _next_skill := 0
var skill := 0
var role_filter := 0
var universe_filter := 0
var query := ""
var search: LineEdit
var portraits: Array[Texture2D] = []
var kits := [Aim.new(false).specs, Aim.new(true).specs]
var _left: float
var _right: float
var _top: float
var _bottom: float
var _width: float
var _accent: Color

func entered() -> void:
	for hero in PROFILES:
		var fallback = load("res://e13/portraits/%s.png" % hero.name_key)
		portraits.append(preload("res://e14/content/catalog.gd").texture("heroes",hero.name_key,fallback))
	if app.route == "select":
		_search_box()
	elif app.route == "skills":
		skill = clampi(_next_skill,0,kits[app.hero].size()-1)
		_next_skill = 0

func _search_box() -> void:
	search = LineEdit.new()
	search.name = "Search"
	search.placeholder_text = l("Cari hero","Search heroes","ヒーローを検索")
	search.max_length = 42
	search.add_theme_font_override("font", FACE)
	search.add_theme_font_size_override("font_size",18)
	search.add_theme_color_override("font_color",WHITE)
	search.add_theme_color_override("font_placeholder_color",MUTED)
	search.add_theme_color_override("caret_color",CYAN)
	search.add_theme_color_override("selection_color",Color("286593"))
	var empty := StyleBoxEmpty.new()
	for state in ["normal","focus","read_only"]:
		search.add_theme_stylebox_override(state,empty)
	add_child(search)
	search.text_changed.connect(func(value: String):
		query = value.strip_edges().to_lower()
		_filter_changed())
	search.text_submitted.connect(func(_value: String): search.release_focus())
	search.focus_entered.connect(queue_redraw)
	search.focus_exited.connect(queue_redraw)
	# The project disables emulated mouse events on touch screens.
	search.gui_input.connect(func(event: InputEvent):
		if event is InputEventScreenTouch and event.pressed:
			search.grab_focus()
			search.edit())

func _word(t: Array) -> String:
	return t[Lexicon.language]

func _name_of(i: int) -> String:
	return Lexicon.get_text(PROFILES[i].name_key)

func _title_of(i: int) -> String:
	return Lexicon.get_text(PROFILES[i].title_key)

func _role(choice: int) -> String:
	return [l("Semua peranan","All roles","全ロール"),l("Pejuang","Fighter","ファイター"),l("Ahli sihir","Mage","メイジ")][choice]

func _world(choice: int) -> String:
	return [l("Semua dunia","All worlds","全世界"),"Alterra Saga",l("Belum ditetap","Unassigned","未設定"),"Terra Saga","Nihilus Saga"][choice]

func results() -> Array:
	var found := []
	for i in PROFILES.size():
		var profile: Dictionary = PROFILES[i]
		if role_filter != 0 and profile.role != role_filter:
			continue
		if universe_filter != 0 and profile.universe != universe_filter:
			continue
		var terms: String = "%s %s %s %s %s" % [profile.name_key,_name_of(i),_title_of(i),_role(profile.role),_world(profile.universe)]
		if query.is_empty() or query in terms.to_lower():
			found.append(i)
	return found

func _filter_changed() -> void:
	var visible_ids := results()
	if not visible_ids.is_empty() and not app.hero in visible_ids:
		app.choose(visible_ids.front())
	queue_redraw()

func _choose(i: int) -> void:
	if i in results() and PROFILES[i].unlocked:
		app.choose(i)
		queue_redraw()

func _can_play() -> bool:
	return PROFILES[app.hero].unlocked and app.hero in results()

func act(id: String) -> void:
	if is_instance_valid(search):
		search.release_focus()
	match id:
		"hero0", "hero1": _choose(int(id.right(1)))
		"role":
			role_filter = (role_filter+1)%3
			_filter_changed()
		"universe":
			universe_filter = (universe_filter+1)%5
			_filter_changed()
		"clear", "clear_all":
			role_filter = 0
			universe_filter = 0
			query = ""
			search.clear()
			_filter_changed()
		"ready":
			if _can_play(): app.go("lobby")
		"play":
			if _can_play(): app.go("mode")
		"detail", "select", "skins", "skills": app.go(id)
		"zoom_in": app.stage.magnify(1.18)
		"zoom_out": app.stage.magnify(1.0/1.18)
		"reset": app.stage.reset_view()
		_:
			if id.begins_with("skill"):
				var index := int(id.right(1))
				if app.route == "skills":
					skill = index
					queue_redraw()
				else:
					_next_skill = index
					app.go("skills")
			else:
				super.act(id)

func key(event: InputEventKey) -> bool:
	if is_instance_valid(search) and search.has_focus():
		if event.keycode == KEY_ESCAPE:
			search.release_focus()
			return true
		return false
	if app.route == "skills":
		match event.keycode:
			KEY_DOWN, KEY_RIGHT: skill = (skill+1)%kits[app.hero].size()
			KEY_UP, KEY_LEFT: skill = posmod(skill-1,kits[app.hero].size())
			_: return false
		queue_redraw()
		return true
	match event.keycode:
		KEY_1, KEY_2: _choose(0 if event.keycode == KEY_1 else 1)
		KEY_RIGHT, KEY_LEFT: _choose(1-app.hero)
		KEY_ENTER, KEY_KP_ENTER:
			if app.route == "select": act("ready")
			elif app.route == "lobby": act("play")
			else: return false
		_: return false
	return true

func paint() -> void:
	var page: String = app.route
	_left = 46 + maxf(0,(size.x-1590)*0.5)
	_width = clampf((size.x-1280)*0.17+348,348,398)
	_right = size.x-_left-_width
	_top = 134 + (size.y-720)*0.33
	_bottom = _top+546
	_accent = CYAN if app.hero == 0 else PINK
	var center := Vector2(size.x*0.5,_top+248)
	app.preview(center,510+minf(70,(size.y-720)*0.35))
	var title: String
	var sub: String
	match page:
		"lobby":
			title = l("Lobi Hero","Hero Lobby","ヒーローロビー")
			sub = l("Pasukan biru","Azure team","青チーム")
		"select":
			title = l("Pilih Hero","Hero Select","ヒーロー選択")
			sub = l("Senarai hero","Hero roster","ヒーロー一覧")
		"detail":
			title = l("Profil Hero","Hero Details","ヒーロー詳細")
			sub = _title_of(app.hero)
		"skills":
			title = l("Kemahiran","Skills","スキル")
			sub = _name_of(app.hero)+"   /   "+_role(PROFILES[app.hero].role)
		"skins":
			title = l("Koleksi Kostum","Skin Showcase","スキン展示")
			sub = _name_of(app.hero)
	head(title,sub)
	btn("language",Rect2(size.x-252,33,128,53),Lexicon.LANGUAGES[Lexicon.language],"ghost","globe")
	btn("settings",Rect2(size.x-107,33,61,53),"","ghost","gear")
	_shade()
	_orbit(center.x)
	match page:
		"lobby": _lobby()
		"select": _select()
		"detail": _detail()
		"skills": _skills()
		"skins": _skins()

func _shade() -> void:
	# Keep the skyline visible along the sides, with a darker reading area
	# over both banks. Let the full stage light through in the middle.
	var dark := Color("040f22ae")
	for side in [-1,1]:
		var x := 0.0 if side < 0 else size.x
		var near: float = x-side*(_left+_width-58)
		var edge: float = near-side*127
		var colors := PackedColorArray([dark,Color(dark,0),Color(dark,0),dark])
		draw_rect(Rect2(minf(near,x),109,absf(near-x),size.y-109),dark)
		draw_polygon(PackedVector2Array([Vector2(near,109),Vector2(edge,109),Vector2(edge,size.y),Vector2(near,size.y)]),colors)

func _orbit(x: float) -> void:
	btn("zoom_out",Rect2(x-145,19,49,56),"","ghost","minus")
	btn("zoom_in",Rect2(x+96,19,49,56),"","ghost","plus")
	btn("reset",Rect2(x-85,19,170,56),l("Set semula","Reset view","視点リセット"),"ghost","eye")
	tx(l("Seret untuk putar","Drag to rotate","ドラッグで回転"),Vector2(x,83),15,MUTED,1)

func _thread(p: Vector2, length: float, c: Color=GOLD) -> void:
	line(p,p+Vector2(length,0),Color(c,0.47))
	star(p,4,c)
	star(p+Vector2(length,0),4,c)

func _section(title: String, p: Vector2, note: String="") -> void:
	tx(title,p,21,WHITE,0,true,_width-110)
	tx(note,p+Vector2(_width,0),16,GOLD,2,false,106)
	_thread(p+Vector2(2,25),_width-4)

func _paragraph(s: String, p: Vector2, w: float, max_lines: int=4, pixels: int=18) -> void:
	var align := HORIZONTAL_ALIGNMENT_LEFT
	while pixels>14 and FACE.get_multiline_string_size(s,align,w,pixels).y>max_lines*FACE.get_height(pixels)+2:
		pixels -= 1
	draw_multiline_string(FACE,p+Vector2(0,FACE.get_ascent(pixels)),s,align,w,pixels,max_lines,MUTED)

func _portrait(i: int, r: Rect2, number: int) -> void:
	var id := "hero%d" % i
	var profile: Dictionary = PROFILES[i]
	var selected: bool = i == app.hero
	var tone := CYAN if i == 0 else PINK
	var rim := GOLD if selected else (tone if hot(id) else Color(tone,0.45))
	var a := r.position
	var b := r.end
	var mid := r.get_center()
	var w := r.size.x
	var face := Vector2(mid.x,a.y+w*0.50)
	panel(r,Color("0c2137") if i == 0 else Color("251632"),rim,13)
	glow(face,w*0.52,Color(tone,0.38))
	for fraction in [0.35,0.39]:
		draw_arc(face,w*fraction,0,TAU,56,Color(tone,0.32),1,true)
	for k in 12:
		star(face+Vector2.from_angle(k*TAU/12)*w*0.39,4,Color(tone,0.65))
	var box := Rect2(a+Vector2(2,1),Vector2(w-4,w-4))
	draw_texture_rect(portraits[i],box,false,WHITE if profile.unlocked else MUTED)
	var shade := Color("080e22")
	var top := b.y-102
	var fade := b.y-60
	draw_polygon(PackedVector2Array([Vector2(a.x+1,top),Vector2(b.x-1,top),Vector2(b.x-1,fade),Vector2(a.x+1,fade)]),
		PackedColorArray([Color(shade,0),Color(shade,0),shade,shade]))
	draw_colored_polygon(PackedVector2Array([Vector2(a.x+1,fade),Vector2(b.x-1,fade),b-Vector2(1,1),Vector2(a.x+13,b.y-1),Vector2(a.x+1,b.y-13)]),shade)
	tx(_name_of(i),Vector2(mid.x,b.y-46),23,WHITE,1,true,w-20)
	tx(_role(profile.role),Vector2(mid.x,b.y-19),15,tone,1,false,w-20)
	tx("%02d"%number,a+Vector2(13,20),14,rim)
	if profile.unlocked:
		hit(id,r)
	else:
		icon("shield",Vector2(b.x-23,a.y+23),13,MUTED)
	if selected:
		var check := Vector2(b.x-21,a.y+21)
		draw_circle(check,13,GOLD,true,-1,true)
		icon("check",check,8,NIGHT)
		line(a+Vector2(13,1),Vector2(b.x-13,a.y+1),GOLD,2.5)
		line(Vector2(a.x+13,b.y-1),b-Vector2(13,1),GOLD,2.5)
		star(Vector2(mid.x,b.y),7,GOLD)

func _grid(p: Vector2) -> void:
	var items := results()
	var w := (_width-16)*0.5
	for j in items.size():
		_portrait(items[j],Rect2(p+Vector2(j*(w+16),0),Vector2(w,220)),items[j]+1)

func _measure(p: Vector2, value: String, caption: String, c: Color) -> void:
	var bar := _width*0.45
	tx(caption,p,14,MUTED)
	tx(value,p+Vector2(bar,0),20,WHITE,2)
	for j in 8:
		var x := p.x+bar*j/8
		var y := p.y+18
		var d := bar/8-2
		draw_colored_polygon(PackedVector2Array([Vector2(x+2,y),Vector2(x+d+2,y),Vector2(x+d,y+5),Vector2(x,y+5)]),c)

func _identity(x: float) -> void:
	var i: int = app.hero
	var profile: Dictionary = PROFILES[i]
	var p := Vector2(x,_top+18)
	star(p+Vector2(10,0),11,_accent)
	var origin := _world(profile.universe)
	if profile.universe == 2:
		origin = l("Dunia belum ditetapkan","Universe unassigned","出身世界未設定")
	tx(origin.to_upper(),p+Vector2(32,0),16,_accent)
	tx(_name_of(i).to_upper(),p+Vector2(-2,59),53,WHITE,0,true,_width)
	tx(_title_of(i),p+Vector2(1,113),24,GOLD,0,true,_width)
	_thread(p+Vector2(3,148),_width-6,_accent)
	tx(_role(profile.role),p+Vector2(0,180),19,WHITE,0,false,132)
	tx(l("Kesukaran","Difficulty","難易度"),p+Vector2(_width-77,180),15,MUTED,2,false,_width-218)
	for j in 3:
		var q := p+Vector2(_width-54+j*22,180)
		var c := GOLD if j < profile.difficulty else Color("355068")
		draw_colored_polygon(PackedVector2Array([q+Vector2(0,-9),q+Vector2(6,0),q+Vector2(0,9),q+Vector2(-6,0)]),c)
	_measure(p+Vector2(0,232),"1 200","HP",MINT)
	_measure(p+Vector2(_width*0.55,232),"500",l("Mana","Mana","マナ"),CYAN)

func _style() -> String:
	if app.hero == 0:
		return l("Serang dari jauh dengan Denyut. Gunakan Langkah untuk mengelak dan Pulih untuk kekal di lorong.",
			"Poke from range with Pulse. Dodge with Step and use Restore to stay in your lane.",
			"波動で遠くから攻撃し、瞬歩で敵の攻撃をかわす。回復でレーンを維持しよう。")
	return l("Kawal laluan dengan perangkap. Kumpul tanda pada musuh sebelum meletupkan klon.",
		"Block paths with traps. Stack marks on enemies before your decoy explodes.",
		"罠で進路を塞ぎ、分身が爆発する前に敵に印を重ねよう。")

func _skill_icon(slot: int, p: Vector2, selected: bool) -> void:
	var code: String = kits[app.hero][slot].code
	if slot == 0 and app.hero == 0:
		code = "tide"
	var rim := GOLD if selected else Color(_accent,0.6)
	draw_circle(p,29,NIGHT,true,-1,true)
	draw_circle(p,25,TINT[code].darkened(0.3),true,-1,true)
	glow(p,26,TINT[code])
	draw_texture_rect(SIGILS[code],Rect2(p-Vector2(22,22),Vector2(44,44)),false)
	draw_arc(p,27,0,TAU,48,rim,1.5,true)
	if selected:
		draw_arc(p,31,-PI*0.84,-PI*0.16,28,GOLD,1.3,true)
		star(p+Vector2(0,-31),5,GOLD)

func _slot_label(slot: int) -> String:
	if slot != 0:
		return Aim.LABELS[slot]
	return _word(PASSIVE) if app.hero == 1 else l("Asas","Basic","通常")

func _runes(p: Vector2) -> void:
	var count: int = kits[app.hero].size()
	var pitch := (_width-62)/(count-1)
	for i in count:
		var id := "skill%d" % i
		var q := p+Vector2(31+i*pitch,0)
		_skill_icon(i,q,hot(id))
		tx(_slot_label(i),q+Vector2(0,43),14,MUTED,1,false,61)
		hit(id,Rect2(q-Vector2(31,32),Vector2(62,86)))

func _skill_list(x: float) -> void:
	_section(l("Kemahiran","Skills","スキル"),Vector2(x,_top+11))
	var data: Array = kits[app.hero]
	for i in data.size():
		var id := "skill%d" % i
		var p := Vector2(x,_top+84+i*81)
		var selected: bool = app.route == "skills" and i == skill
		if selected or hot(id):
			var rim := GOLD if selected else _accent
			panel(Rect2(p-Vector2(6,39),Vector2(_width+12,77)),Color(rim,0.1),Color(rim,0.44),10)
		_skill_icon(i,p+Vector2(34,0),selected or hot(id))
		var name_text := _word(SKILL_NAMES[data[i].code])
		var tag: String = Aim.LABELS[i] + "    /    " + l("Aktif","Active","アクティブ")
		if i == 0:
			tag = _slot_label(i)
			if app.hero == 1:
				name_text = _word(SKILL_NAMES.marks)
		elif i == 4:
			tag = "R    /    " + l("Mutlak","Ultimate","アルティメット")
		tx(tag,p+Vector2(85,-14),14,_accent)
		tx(name_text,p+Vector2(85,10),19,WHITE,0,false,_width-112)
		icon("right",p+Vector2(_width-12,0),8,GOLD if selected else MUTED)
		hit(id,Rect2(p-Vector2(6,39),Vector2(_width+12,77)))

func _lobby() -> void:
	_identity(_left)
	_paragraph(_style(),Vector2(_left,_top+298),_width,3)
	_runes(Vector2(_left,_top+420))
	btn("skills",Rect2(_left,_bottom-52,_width,52),l("Kemahiran","Skills","スキル"),"normal","book")
	_section(l("Hero pilihan","Selected hero","選択中のヒーロー"),Vector2(_right,_top+12),l("Sedia","Ready","準備完了"))
	_grid(Vector2(_right,_top+64))
	btn("select",Rect2(_right,_top+311,_width,54),l("Tukar hero","Change hero","ヒーロー変更"),"normal","person")
	_profile_actions(_right,_top+381)
	btn("play",Rect2(_right,_bottom-72,_width,72),l("Main","Play","プレイ"),"gold" if _can_play() else "disabled","play")

func _profile_actions(x: float, y: float) -> void:
	var half := (_width-12)*0.5
	btn("detail",Rect2(x,y,half,54),l("Profil","Details","詳細"),"normal","book")
	btn("skins",Rect2(x+half+12,y,half,54),l("Kostum","Skins","スキン"),"normal","eye")

func _select() -> void:
	var p := Vector2(_left,_top)
	var box := Rect2(p,Vector2(_width,52))
	panel(box,Color("040e22df"),CYAN if search.has_focus() else Color("4c728d"),9)
	icon("search",p+Vector2(25,26),12,CYAN)
	search.position = p+Vector2(50,1)
	search.size = Vector2(_width-100,50)
	if not search.text.is_empty() or role_filter != 0 or universe_filter != 0:
		var erase := p+Vector2(_width-24,26)
		icon("close",erase,9,WHITE if hot("clear") else MUTED)
		hit("clear",Rect2(erase-Vector2(24,24),Vector2(48,48)))
	var half := (_width-12)*0.5
	for i in 2:
		var id := "role" if i == 0 else "universe"
		var label: String = _role(role_filter) if i == 0 else _world(universe_filter)
		var filtered := role_filter != 0 if i == 0 else universe_filter != 0
		var at := p+Vector2(i*(half+12),68)
		var area := Rect2(at,Vector2(half,48))
		var c := CYAN if filtered or hot(id) else MUTED
		panel(area,Color(INK,0.88),Color(c,0.58),7)
		tx(label,at+Vector2(12,24),16,c,0,false,half-46)
		icon("right",at+Vector2(half-16,24),7,c)
		hit(id,area)
	var items := results()
	_section(l("Hero","Heroes","ヒーロー"),p+Vector2(0,151),"%02d   /   %02d" % [items.size(),PROFILES.size()])
	if items.is_empty():
		icon("search",p+Vector2(_width/2,258),20,MUTED)
		tx(l("Tiada padanan","No heroes found","該当するヒーローなし"),p+Vector2(_width/2,314),19,WHITE,1)
		btn("clear_all",Rect2(_left,_top+360,_width,52),l("Kosongkan carian","Reset filters","検索条件をクリア"))
	else:
		_grid(p+Vector2(0,201))
	btn("ready",Rect2(_left,_bottom-72,_width,72),l("Sedia","Ready","準備完了"),"gold" if _can_play() else "disabled","check")
	_identity(_right)
	_runes(Vector2(_right,_top+369))
	_profile_actions(_right,_bottom-54)

func _detail() -> void:
	_identity(_left)
	_section(l("Gaya permainan","Play style","戦い方"),Vector2(_left,_top+319))
	_paragraph(_style(),Vector2(_left,_top+364),_width)
	btn("select",Rect2(_left,_bottom-54,_width,54),l("Pilih hero","Select hero","ヒーロー選択"),"gold","person")
	_skill_list(_right)
	var half := (_width-12)*0.5
	btn("skills",Rect2(_right,_bottom-54,half,54),l("Kemahiran","Skills","スキル"),"normal","book")
	btn("skins",Rect2(_right+half+12,_bottom-54,half,54),l("Kostum","Skins","スキン"),"normal","eye")

func _skills() -> void:
	_skill_list(_left)
	var p := Vector2(_right,_top+28)
	var spec: Dictionary = kits[app.hero][skill]
	var code: String = spec.code if skill > 0 else "marks"
	var basic: bool = skill == 0 and app.hero == 0
	var label: String = _slot_label(skill)
	_skill_icon(skill,p+Vector2(34,12),true)
	tx(_name_of(app.hero).to_upper()+"   /   "+label,p+Vector2(87,12),18,_accent)
	var title := _word(SKILL_NAMES[code]) if not basic else _word(SKILL_NAMES.A)
	tx(title,p+Vector2(0,88),29,WHITE,0,true,_width)
	_thread(p+Vector2(3,132),_width-6)
	var body := _word(DESCRIPTIONS[code])
	if basic:
		body = l("Serangan asas Hana mengikut sasaran dan memberi 120 kerosakan. Hana tiada kemahiran pasif.",
			"Hana’s basic attack follows its target and deals 120 damage. She has no passive skill.",
			"ハナの通常攻撃は対象を追尾し、120ダメージを与える。パッシブスキルはない。")
	_paragraph(body,p+Vector2(0,160),_width,6,19)
	if skill > 0 or basic:
		var fields := [l("Mana","Mana","マナ"),l("Masa pulih","Cooldown","再使用時間"),l("Jarak","Range","射程")]
		var values := [str(spec.cost),String.num(spec.cd,1)+" "+l("s","s","秒"),str(spec.reach)+" m" if spec.reach else l("Diri","Self","自身")]
		for j in 3:
			var at := p+Vector2(0,373+j*57)
			line(at-Vector2(0,27),at+Vector2(_width,-27),Color(MUTED,0.25))
			tx(fields[j],at,17,MUTED)
			tx(values[j],at+Vector2(_width,0),21,_accent,2)
	else:
		_section(l("Tempoh tanda","Mark duration","印の持続時間"),p+Vector2(0,384),"4 "+l("s","s","秒"))

func _skins() -> void:
	_section(l("Koleksi","Collection","コレクション"),Vector2(_left,_top+12),"02   /   02")
	_grid(Vector2(_left,_top+64))
	btn("detail",Rect2(_left,_bottom-54,_width,54),l("Profil hero","Hero details","ヒーロー詳細"),"normal","book")
	var p := Vector2(_right,_top+39)
	tx(_name_of(app.hero).to_upper(),p,22,_accent)
	tx(_title_of(app.hero),p+Vector2(0,63),32,WHITE,0,true,_width)
	_thread(p+Vector2(2,111),_width-4)
	tx(l("Kostum asal","Original skin","初期スキン"),p+Vector2(0,150),20,GOLD)
	var text: String
	if app.hero == 0:
		text = l("Hud ungu, visor emas dan perisai gangsa di bahu kanan membentuk pakaian tempur Hana.",
			"A violet hood frames Hana’s golden visor. Overlapping bronze plates guard her right shoulder.",
			"紫のフードに金色のバイザー。重ねた青銅の装甲がハナの右肩を守る。")
	else:
		text = l("Topi dam ungu dan putih dengan loceng emas serta lengan kembang melengkapkan gaya badut Marisa.",
			"Golden bells tip Marisa’s purple and white chequered cap. Puffed sleeves complete her jester costume.",
			"紫と白の市松模様の帽子に金の鈴。ふくらんだ袖がマリサの道化師姿を引き立てる。")
	_paragraph(text,p+Vector2(0,187),_width,5)
	icon("check",p+Vector2(12,355),11,MINT)
	tx(l("Sedang dipakai","Equipped","装備中"),p+Vector2(38,355),19,MINT)
	btn("select",Rect2(_right,_bottom-54,_width,54),l("Pilih hero","Select hero","ヒーロー選択"),"gold","person")

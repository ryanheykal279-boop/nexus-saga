extends Control
## A single scene hosts the front end. The pause overlay never creates a hero.
signal closed
const prefs = preload("res://e13/prefs.gd")
const Safe = preload("res://e13/safe.gd")
const Stage = preload("res://e13/stage.gd")
const Intro = preload("res://e13/intro.gd")
const Menu = preload("res://e13/menu.gd")
const Heroes = preload("res://e13/heroes.gd")
const Settings = preload("res://e13/settings.gd")
# Warm shared scripts on the main thread before the match scene loader runs.
const BattleView = preload("res://e13/match.gd")
const ActorView = preload("res://e12/visuals.gd")
const MATCHES := ["res://e13/hana.tscn","res://e13/marisa.tscn"]
const ROUTES := {
	"splash":Intro,"logo":Intro,"loading":Intro,
	"main":Menu,"mode":Menu,"prep":Menu,
	"lobby":Heroes,"select":Heroes,"detail":Heroes,"skills":Heroes,"skins":Heroes,
	"profile":Settings,"settings":Settings,"language":Settings,"graphics":Settings,"audio":Settings
}
@export var studio_lockup: Texture2D
var overlay_mode := false
var hero := 0
var page
var stage
var route := ""
var age := 0.0
var progress := 0.0
var history: Array[String] = []
var arena: PackedScene
var _loading := ""
var _status := []
var _changing := false
var _safe := Vector4.ZERO
var _area := Control.new()
var _motion: Tween
var failed := false

func _ready() -> void:
	var start := "settings"
	if not overlay_mode:
		preload("res://e14/content/catalog.gd").boot()
		prefs.load_settings()
		prefs.apply(get_viewport())
		start = prefs.entry
		prefs.entry = "splash"
		stage = Stage.new()
		add_child(stage)
		stage.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		stage.mouse_filter = MOUSE_FILTER_IGNORE
	else:
		var scrim := ColorRect.new()
		scrim.color = Color("040b1bea")
		add_child(scrim)
		scrim.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	hero = prefs.hero
	add_child(_area)
	resized.connect(layout)
	layout()
	if not overlay_mode and start!="splash":
		_request()
	_show(start)

func layout() -> void:
	_safe = Safe.insets(get_viewport())
	var usable := size-Vector2(_safe.x+_safe.z,_safe.y+_safe.w)
	var ratio := maxf(0.01,minf(usable.x/1280.0,usable.y/720.0))
	_area.position=Vector2(_safe.x,_safe.y)
	_area.scale=Vector2.ONE*ratio
	_area.size=usable/ratio
	if page:
		page.size=_area.size
		page.queue_redraw()

func _request() -> void:
	if _loading!="" or overlay_mode:
		return
	failed=false
	progress=0
	arena=null
	_loading=MATCHES[hero]
	var error := ResourceLoader.load_threaded_request(_loading,"PackedScene")
	if error!=OK:
		_loading=""
		failed=true

func _process(dt:float) -> void:
	age+=dt
	if _loading!="":
		var status:=ResourceLoader.load_threaded_get_status(_loading,_status)
		if status==ResourceLoader.THREAD_LOAD_LOADED:
			arena=ResourceLoader.load_threaded_get(_loading)
			_loading=""
			progress=1.0
			if arena.resource_path!=MATCHES[hero]: _request()
			page.queue_redraw()
		elif status!=ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			_loading=""
			failed=true
			page.queue_redraw()
		elif not _status.is_empty():
			progress=maxf(progress,minf(0.96,_status[0]))
	if route in ["splash","logo","loading"]:
		page.queue_redraw()

func choose(index:int) -> void:
	if index==hero or index not in [0,1] or overlay_mode:
		return
	hero=index
	prefs.hero=index
	prefs.save()
	_request()
	page.queue_redraw()

func preview(center:Vector2,height:float,zoom:float=1.0) -> void:
	if stage:
		stage.present(hero,_area.position+center*_area.scale,height*_area.scale.x,zoom)

func _show(next:String) -> void:
	if _motion: _motion.kill()
	if page:
		page.mouse_filter=MOUSE_FILTER_IGNORE
		page.hide()
		page.queue_free()
	route=next
	age=0
	if next=="loading" and not arena: _request()
	if stage:
		stage.visible = next!="splash"
		if next in ["splash","logo","graphics","language","settings","audio","mode","prep"]:
			stage.present(-1,Vector2.ZERO,0)
		else:
			stage.reset_view()
	page=ROUTES[next].new()
	page.name=next.capitalize().replace(" ","")
	page.app=self
	page.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if next=="splash": page.studio_lockup=studio_lockup
	page.size=_area.size
	_area.add_child(page)
	page.entered()
	if not prefs.reduced and ROUTES[next]!=Intro:
		page.modulate.a=0.18
		page.position.y=12
		_motion=create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_motion.tween_property(page,"position:y",0,0.2)
		_motion.tween_property(page,"modulate:a",1.0,0.18)

func go(next:String) -> void:
	if _changing or next==route: return
	if next=="match":
		if failed:
			_request()
			return
		if arena and progress>=1 and arena.resource_path==MATCHES[hero]:
			_changing=true
			_launch.call_deferred()
		return
	if not ROUTES.has(next) or (overlay_mode and next not in ["settings","language","graphics","audio"]):
		return
	if next=="main": history.clear()
	elif next in history: history.resize(history.find(next))
	elif ROUTES[route]!=Intro: history.append(route)
	_show(next)

func _launch() -> void:
	if get_tree().change_scene_to_packed(arena)!=OK:
		_changing=false
		failed=true
		page.queue_redraw()

func refresh() -> void:
	_show(route)

func back() -> void:
	if _changing or ROUTES[route]==Intro: return
	if not history.is_empty():
		_show(history.pop_back())
	elif overlay_mode:
		_changing=true
		closed.emit()
	elif route!="main":
		go("main")

func _input(event:InputEvent) -> void:
	if _changing or not page: return
	if event is InputEventKey and event.pressed and not event.echo:
		var focus := get_viewport().gui_get_focus_owner()
		if focus is LineEdit:
			if event.keycode in [KEY_ESCAPE,KEY_ENTER,KEY_KP_ENTER]:
				focus.release_focus()
				get_viewport().set_input_as_handled()
			return
		page.navigate(event)
		get_viewport().set_input_as_handled()

func _notification(what:int) -> void:
	if what==NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready():
		if route=="main": get_tree().quit()
		else: back()
